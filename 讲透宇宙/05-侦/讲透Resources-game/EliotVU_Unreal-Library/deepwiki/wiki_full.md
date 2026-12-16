# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This page provides a quick introduction to loading and inspecting Unreal Engine packages using UELib. For information about supported games and engine versions, see [Supported Games and Engine Versions](#1.2). For detailed architectural concepts, see [Core Architecture](#2).

---

## Purpose and Scope

This guide covers the essential steps to:
- Install the UELib NuGet package
- Load an Unreal package file (.upk, .u, .uasset)
- Initialize and deserialize package objects
- Access and inspect exported objects
- Perform common operations like decompilation

**Note**: This library is read-only by default. Packages are deserialized into memory structures but not modified on disk.

---

## Installation

UELib is distributed as a NuGet package. Install it using the Package Manager Console:

```
Install-Package Eliot.UELib
```

Or via the .NET CLI:

```
dotnet add package Eliot.UELib
```

The library targets multiple frameworks: `.NET Framework 4.8`, `.NET Standard 2.0`, `.NET Standard 2.1`, `.NET 8.0`, and `.NET 9.0`.

**Sources**: [src/Eliot.UELib.csproj:1-103](), [README.md:22-26]()

---

## Basic Package Loading Workflow

```mermaid
flowchart TD
    Start["Package File<br/>(.upk, .u, .uasset)"]
    Load["UnrealLoader.LoadPackage()"]
    Summary["PackageFileSummary<br/>Deserialized"]
    Detect["Build Detection<br/>(GameBuild system)"]
    Init["package.InitializePackage()"]
    Tables["Construct Name/Import/Export<br/>Tables"]
    Objects["Deserialize UObject<br/>Instances"]
    Ready["Objects Ready<br/>for Access"]
    
    Start --> Load
    Load --> Summary
    Summary --> Detect
    Detect --> Init
    Init --> Tables
    Tables --> Objects
    Objects --> Ready
    
    Ready --> Inspect["Inspect: obj.Name, obj.Class"]
    Ready --> Decompile["Decompile: class.Decompile()"]
    Ready --> Export["Export: obj.ExportTable.SerialSize"]
```

**Sources**: [README.md:34-66](), [src/UnrealPackage.cs:1-1527]()

---

## Loading a Package

### Step 1: Load Package Header

Use `UnrealLoader.LoadPackage()` to open and deserialize the package header:

```csharp
using UELib;

var package = UnrealLoader.LoadPackage(@"C:\Path\To\Package.upk", System.IO.FileAccess.Read);
```

This operation:
1. Opens a `FileStream` to the package file
2. Deserializes the `PackageFileSummary` (version, table offsets, flags)
3. Auto-detects the game build using `BuildAttribute` matching (see [Build Detection and GameBuild System](#5.1))
4. Reads the name table, import table, and export table (metadata only)

At this point, **no objects have been deserialized yet**—only table entries are in memory.

**Sources**: [README.md:37-39](), [src/UnrealPackage.cs:86-104]()

---

### Step 2: Initialize Package Objects

Call `InitializePackage()` to construct and deserialize all objects:

```csharp
package.InitializePackage();
```

This operation:
1. Constructs `UObject` instances for each export table entry
2. Links outer/class references using the import and export tables
3. Deserializes each object's data from its serial buffer
4. Resolves dependencies (e.g., super classes, properties)

**Platform Consideration**: For packages cooked for console platforms, you may need to explicitly set the platform:

```csharp
package.CookerPlatform = BuildPlatform.Console;
```

**Sources**: [README.md:44-45](), [src/UnrealPackage.cs:1529-1634](), [src/Core/Classes/UObject.cs:154-237]()

---

## Accessing Package Data

### Object Iteration

After initialization, iterate through `package.Objects`:

```csharp
foreach (var obj in package.Objects)
{
    // Determine if object is an export or import
    if ((int)obj > 0)
    {
        Console.WriteLine($"Export: {obj.Name}");
    }
    else if ((int)obj < 0)
    {
        Console.WriteLine($"Import: {obj.Name}");
    }
}
```

**Key Properties**:
- `obj.Name`: The object's name (type: `UName`)
- `obj.Class`: The object's class (type: `UClass`, null for imports and UClass objects themselves)
- `obj.Outer`: The parent object (e.g., for `Core.Object.Vector.X`, the outer is `Vector`)
- `obj.PackageIndex`: The resource index (positive for exports, negative for imports)
- `obj.ObjectFlags`: The object's flags (type: `UnrealFlags<ObjectFlag>`)

**Sources**: [README.md:47-65](), [src/Core/Classes/UObject.cs:22-68]()

---

### Distinguishing Exports and Imports

```mermaid
graph LR
    Object["UObject"]
    
    Object -->|"(int)obj > 0"| Export["Export<br/>Defined in this package<br/>Has ExportTable"]
    Object -->|"(int)obj < 0"| Import["Import<br/>External reference<br/>Has ImportTable"]
    Object -->|"(int)obj == 0"| None["None<br/>(should not occur)"]
    
    Export --> ExportData["• obj.ExportTable.SerialSize<br/>• obj.ExportTable.SerialOffset<br/>• obj.Buffer (data stream)"]
    Import --> ImportData["• obj.ImportTable.ClassName<br/>• obj.ImportTable.PackageName<br/>• No serialized data"]
```

**Exports** are objects defined in the current package. They have:
- An entry in the export table (`obj.ExportTable`)
- Serialized data that can be deserialized
- A buffer containing object properties and bytecode (if applicable)

**Imports** are references to objects defined in other packages. They have:
- An entry in the import table (`obj.ImportTable`)
- No serialized data in this package
- Used for resolving cross-package dependencies

**Sources**: [README.md:50-58](), [src/Core/Classes/UObject.cs:44-48](), [src/Core/Tables/UExportTableItem.cs:1-551]()

---

## Common Operations

### Decompiling Classes

To decompile a class to UnrealScript:

```csharp
foreach (var obj in package.Objects)
{
    if (obj is UClass classObj && (int)obj > 0)
    {
        string unrealScript = classObj.Decompile();
        Console.WriteLine(unrealScript);
    }
}
```

The `Decompile()` method reconstructs:
- Class declaration with extends/within clauses
- Property declarations
- Function signatures and implementations
- Default properties blocks

**Sources**: [src/Core/Classes/UClass.cs:1-958]()

---

### Inspecting Object Properties

To access an object's path and metadata:

```csharp
var obj = package.Objects[someIndex];

// Full hierarchical path (e.g., "Core.Object.Vector")
string path = obj.GetPath();

// Reference path with class (e.g., "Class'Core.Object.Vector'")
string refPath = obj.GetReferencePath();

// Object flags
if (obj.ObjectFlags.HasFlag(ObjectFlag.Public))
{
    Console.WriteLine($"{obj.Name} is public");
}
```

**Sources**: [README.md:60-64](), [src/Core/Classes/UObject.cs:632-657]()

---

### Accessing Bytecode and Script

For structs and functions with executable code:

```csharp
if (obj is UStruct structObj && structObj.ByteCodeManager != null)
{
    // Access the bytecode decompiler
    var bytecode = structObj.ByteCodeManager;
    
    // Decompile to statements
    structObj.DecompileScript();
}
```

**Sources**: [src/Core/Classes/UStruct.cs:70](), [src/Core/Classes/UFunction.cs:1-240]()

---

## Package Information

```mermaid
graph TB
    Package["UnrealPackage"]
    
    Package --> Summary["Summary<br/>(PackageFileSummary)"]
    Package --> Stream["Stream<br/>(UPackageStream)"]
    Package --> Tables["Tables"]
    Package --> Objects["Objects<br/>(List&lt;UObject&gt;)"]
    Package --> Build["Build<br/>(GameBuild)"]
    
    Summary --> Version["• Version<br/>• LicenseeVersion<br/>• EngineVersion<br/>• CompressionFlags"]
    
    Tables --> NameTable["Names<br/>(UNameTableItem[])"]
    Tables --> ImportTable["Imports<br/>(UImportTableItem[])"]
    Tables --> ExportTable["Exports<br/>(UExportTableItem[])"]
    
    Build --> BuildName["BuildName<br/>(e.g., UT2004, Borderlands2)"]
    Build --> Generation["Generation<br/>(UE1, UE2, UE3, UE4)"]
    Build --> Branch["EngineBranch<br/>(Game-specific behavior)"]
```

Access package-level information:

```csharp
Console.WriteLine($"Package: {package.PackageName}");
Console.WriteLine($"Version: {package.Summary.Version}");
Console.WriteLine($"Licensee Version: {package.Summary.LicenseeVersion}");
Console.WriteLine($"Build: {package.Build.Name}");
Console.WriteLine($"Generation: {package.Build.Generation}");
```

**Sources**: [src/UnrealPackage.cs:86-1527](), [README.md:37-42]()

---

## Working with Specific Object Types

### UClass Objects

```csharp
if (obj is UClass classObj)
{
    // Class-specific properties
    var classFlags = classObj.ClassFlags;
    var within = classObj.Within;
    var configName = classObj.ConfigName;
    
    // Enumerate class members
    foreach (var prop in classObj.EnumerateFields<UProperty>())
    {
        Console.WriteLine($"Property: {prop.Name}");
    }
    
    foreach (var func in classObj.EnumerateFields<UFunction>())
    {
        Console.WriteLine($"Function: {func.Name}");
    }
}
```

**Sources**: [src/Core/Classes/UClass.cs:1-958]()

### UFunction Objects

```csharp
if (obj is UFunction funcObj)
{
    // Function metadata
    var functionFlags = funcObj.FunctionFlags;
    var returnProp = funcObj.ReturnProperty;
    var nativeToken = funcObj.NativeToken;
    
    // Check function type
    bool isOperator = funcObj.IsOperator();
    bool isDelegate = funcObj.IsDelegate();
    
    // Enumerate parameters
    foreach (var param in funcObj.EnumerateFields<UProperty>())
    {
        if (param.PropertyFlags.HasFlag(PropertyFlag.Parm))
        {
            Console.WriteLine($"Parameter: {param.Name}");
        }
    }
}
```

**Sources**: [src/Core/Classes/UFunction.cs:1-240]()

### UProperty Objects

```csharp
if (obj is UProperty propObj)
{
    // Property metadata
    var propertyFlags = propObj.PropertyFlags;
    var arrayDim = propObj.ArrayDim;
    var categoryName = propObj.CategoryName;
    
    // Check property characteristics
    bool isReplicated = propObj.PropertyFlags.HasFlag(PropertyFlag.Net);
    bool isEditable = propObj.PropertyFlags.HasFlag(PropertyFlag.Edit);
}
```

**Sources**: [src/Core/Classes/Props/UProperty.cs:1-717]()

---

## Error Handling

Objects may fail to deserialize due to:
- Unsupported game-specific modifications
- Corrupted package data
- Unknown compression formats

Check deserialization status:

```csharp
if (obj.DeserializationState.HasFlag(UObject.ObjectState.Errorlized))
{
    Console.WriteLine($"Failed to deserialize {obj.Name}");
    Console.WriteLine($"Exception: {obj.ThrownException?.Message}");
    Console.WriteLine($"Position: {obj.ExceptionPosition}");
}
```

**Sources**: [src/Core/Classes/UObject.cs:109-121](), [src/Core/Classes/UObject.cs:214-234]()

---

## Complete Example

```csharp
using System;
using System.IO;
using UELib;
using UELib.Core;

class Program
{
    static void Main(string[] args)
    {
        // Load the package
        var package = UnrealLoader.LoadPackage(@"C:\Path\To\Package.upk", FileAccess.Read);
        
        Console.WriteLine($"Package: {package.PackageName}");
        Console.WriteLine($"Version: {package.Summary.Version}");
        Console.WriteLine($"Build: {package.Build.Name}");
        
        // Initialize all objects
        package.InitializePackage();
        
        // Iterate and inspect
        foreach (var obj in package.Objects)
        {
            if ((int)obj <= 0) continue; // Skip imports
            
            Console.WriteLine($"\n{obj.GetReferencePath()}");
            
            // Decompile classes
            if (obj is UClass classObj)
            {
                try
                {
                    string unrealScript = classObj.Decompile();
                    File.WriteAllText($"{classObj.Name}.uc", unrealScript);
                    Console.WriteLine($"  Decompiled class saved");
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"  Decompilation failed: {ex.Message}");
                }
            }
        }
    }
}
```

**Sources**: [README.md:34-66]()

---

## Next Steps

- **Supported Games**: See [Supported Games and Engine Versions](#1.2) for a complete list of compatible games
- **Architecture**: Learn about the [Core Architecture](#2) including the package model and object hierarchy
- **Deserialization**: Understand the [Deserialization System](#3) for details on how binary data is parsed
- **Decompilation**: Explore the [Decompilation System](#4) to understand UnrealScript reconstruction
- **Game-Specific Features**: Review [Game-Specific Support](#5) for custom builds and engine branches

**Sources**: [README.md:1-307]()

---

# Page: Supported Games and Engine Versions

# Supported Games and Engine Versions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Benchmark/Eliot.UELib.Benchmark.csproj](Benchmark/Eliot.UELib.Benchmark.csproj)
- [CHANGELOG.md](CHANGELOG.md)
- [CLI/Eliot.UELib.CLI.csproj](CLI/Eliot.UELib.CLI.csproj)
- [Test/Eliot.UELib.Test.csproj](Test/Eliot.UELib.Test.csproj)
- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)
- [src/GlobalSuppressions.cs](src/GlobalSuppressions.cs)
- [src/Properties/AssemblyInfo.cs](src/Properties/AssemblyInfo.cs)

</details>



This page documents all Unreal Engine versions and specific game titles supported by UELib. The library provides deserialization and decompilation capabilities for packages spanning from Unreal Engine 1 (1998) through early Unreal Engine 4 (2015+), covering approximately 17 years of engine evolution and over 100 distinct game builds.

For information about how build detection and version identification works, see [Build Detection and GameBuild System](#5.1). For details on how game-specific variations are handled through engine branches, see [Engine Branches](#5.2).

---

## Engine Version Support Overview

UELib supports packages across four major Unreal Engine generations, with varying levels of support for custom licensee implementations within each generation.

### Engine Generation Timeline

```mermaid
timeline
    title "Unreal Engine Generations Supported"
    1998-2002 : UE1 (Unreal 1, UT)
              : Package versions 61-69
    2002-2004 : UE2 (UT2003, UT2004)
              : Package versions 100-128
              : AGP Branch (America's Army)
    2004-2006 : UE2.5 (Rainbow Six, Splinter Cell)
              : Package versions 129-150
              : Vengeance Branch
    2006-2015 : UE3 (Gears, UDK, Borderlands)
              : Package versions 400-868
              : Willow Branch
    2014+ : UE4 (Early builds)
          : Package versions 500+
          : Limited support for .uasset format
```

Sources: [CHANGELOG.md:1-212](), [Test/upk/Builds/PackageTests.cs:1-580]()

### Build Generation Enum

The `BuildGeneration` enum categorizes games into major engine families:

| Generation | Description | Code Symbol |
|------------|-------------|-------------|
| **UE1** | Unreal Engine 1 | `BuildGeneration.UE1` |
| **UE2** | Unreal Engine 2 | `BuildGeneration.UE2` |
| **AGP** | America's Army Game Platform | `BuildGeneration.AGP` |
| **Vengeance** | Vengeance Engine (UE2.5) | `BuildGeneration.Vengeance` |
| **UE2X** | Late UE2 variants | `BuildGeneration.UE2X` |
| **UE3** | Unreal Engine 3 | `BuildGeneration.UE3` |
| **UE4** | Unreal Engine 4 (early) | `BuildGeneration.UE4` |

Sources: [Test/upk/Builds/PackageTests.cs:41-42](), [Test/upk/Builds/PackageTests.cs:47]()

---

## Build Detection System

Package files are identified using a combination of package version and licensee version numbers, which are matched against `BuildAttribute` decorators on `BuildName` enum values.

### Detection Flow

```mermaid
flowchart TD
    FileLoad["File Loaded"] --> ReadHeader["Read PackageFileSummary"]
    ReadHeader --> ExtractVersions["Extract Version + LicenseeVersion"]
    
    ExtractVersions --> CheckForced{BuildTarget forced?}
    CheckForced -->|Yes| UseForcedBuild["Use UnrealPackage.BuildTarget"]
    CheckForced -->|No| AutoDetect["Auto-detect via BuildAttribute"]
    
    AutoDetect --> IterateEnums["Iterate BuildName enum values"]
    IterateEnums --> MatchAttr["Match BuildAttribute ranges"]
    MatchAttr --> Found{Match found?}
    
    Found -->|Yes| AssignBuild["Assign UnrealPackage.Build"]
    Found -->|No| DefaultBuild["Fallback to BuildName.Default"]
    UseForcedBuild --> AssignBuild
    
    AssignBuild --> SetupBranch["Configure EngineBranch"]
    DefaultBuild --> SetupBranch
    
    SetupBranch --> InitFlags["Setup flag mappings"]
    InitFlags --> InitTokens["Setup token factory"]
    InitTokens --> Ready["Package ready for deserialization"]
    
    style AutoDetect fill:#f9f9f9
    style MatchAttr fill:#f9f9f9
    style SetupBranch fill:#f9f9f9
```

**Code Entities Referenced:**
- `PackageFileSummary.Version` and `PackageFileSummary.LicenseeVersion` store version identifiers
- `UnrealPackage.BuildTarget` allows manual build override [Test/upk/Builds/PackageTests.cs:335-336]()
- `BuildAttribute` decorates `BuildName` enum values with version ranges
- `UnrealPackage.Build` property holds detected build identity
- `EngineBranch` subclasses customize deserialization behavior

Sources: [Test/upk/Builds/PackageTests.cs:332-346](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-35]()

---

## Supported Games by Engine Generation

### Unreal Engine 1 (1998-2002)

| Game Title | BuildName | Platform | Package Versions | Notes |
|------------|-----------|----------|------------------|-------|
| Unreal 1 | `BuildName.Unreal1` | PC | 61-68 | Base UE1 support |
| Unreal Tournament | `BuildName.UT` | PC | 68-69 | Standard UE1 |
| X-COM Alliance | `BuildName.Unreal1` | PC | 68 | Uses base UE1 format |
| The Wheel of Time | `BuildName.Default` | PC | 68 | Standard UE1 |
| Clive Barker's Undying | `BuildName.Undying` | PC | 61-63 | Custom sound/class handling |

**Special Data Classes:** `USound`, `UTextBuffer`, `UPalette` for Harry Potter and Undying games.

Sources: [Test/upk/Builds/PackageTests.cs:13-28](), [CHANGELOG.md:163-164]()

### Unreal Engine 2 (2002-2004)

| Game Title | BuildName | Platform | Package Versions | Notes |
|------------|-----------|----------|------------------|-------|
| UT2003 | `BuildName.UT2003` | PC | 118 | Standard UE2 |
| UT2004 | `BuildName.UT2004` | PC | 128 | Standard UE2 |
| Devastation | `BuildName.Devastation` | PC | 100 | Early UE2 |
| Unreal II | `BuildName.Unreal2` | PC | 126 | UE2 variant |
| Lemony Snicket | `BuildName.Default` | PC | 123 | Custom property types |

Sources: [Test/upk/Builds/PackageTests.cs:29-36](), [CHANGELOG.md:162-164]()

### AGP Branch (America's Army)

America's Army games use a custom AGP (America's Army Game Platform) branch with package encryption support.

| Game Title | BuildName | Platform | Package Versions | Encrypted |
|------------|-----------|----------|------------------|-----------|
| AA 2.5 | `BuildName.AA2_2_5` | PC | 122/003 | No |
| AA 2.6 | `BuildName.AA2_2_6` | PC | 122/005 | Yes |
| AA Arcade 2.6 | `BuildName.AA2_2_6` | PC | 122/005 | Yes |
| AA Arcade 2.8 | `BuildName.AA2_2_8` | PC | 122/009 | Yes |

**Special Features:** Package decryption support [CHANGELOG.md:59](), custom build generation `BuildGeneration.AGP`.

Sources: [Test/upk/Builds/PackageTests.cs:37-60](), [CHANGELOG.md:207]()

### Vengeance Engine (UE2.5, 2004-2006)

The Vengeance branch covers UE2.5 games with significant engine modifications.

| Game Title | BuildName | Platform | Package Versions | Branch |
|------------|-----------|----------|------------------|--------|
| BioShock 1 | `BuildName.Bioshock` | PC | 133-141 | Vengeance |
| BioShock 2 | `BuildName.Bioshock` | PC | 141 | Vengeance |
| BioShock Infinite | `BuildName.Bioshock_Infinite` | PC | 727-845 | UE3 variant |
| SWAT 4 | `BuildName.SWAT4` | PC | 136 | Vengeance |
| Tribes: Vengeance | `BuildName.TribesVengeance` | PC | 137-143 | Vengeance |
| Thief: Deadly Shadows | `BuildName.Thief_DS` | PC | 133 | Vengeance |
| Deus Ex: Invisible War | `BuildName.DeusEx_IW` | PC | 136 | Vengeance |

Sources: [CHANGELOG.md:204](), [Test/upk/Builds/PackageTests.cs:201-228]()

### Splinter Cell Series (UE2.5)

The Splinter Cell series uses a custom branch with Shadow Strike modifications.

| Game Title | BuildName | Platform | Package Versions | Mode |
|------------|-----------|----------|------------------|------|
| Splinter Cell | `BuildName.SC1` | PC | 126/001 | Base |
| SC: Chaos Theory (Demo) | `BuildName.SCCT_Offline` | PC | 133/008 | Offline |
| SC: Chaos Theory (Full) | `BuildName.SCCT_Offline` | PC | 133/008 | Offline |
| SC: Double Agent | `BuildName.SCDA_Offline` | PC | 141/021 | Offline |
| SC: Double Agent | `BuildName.SCDA_Online` | PC | 141/027 | Online |
| SC: Blacklist | `BuildName.SCBL` | PC | 845/174 | UE3-based |

**Special Features:** Shadow Strike serialization fixes [CHANGELOG.md:95-96](), separate offline/online build configurations.

Sources: [Test/upk/Builds/PackageTests.cs:201-224](), [CHANGELOG.md:45-46](), [CHANGELOG.md:111-112]()

### Rainbow Six Series (UE2.5)

| Game Title | BuildName | Platform | Package Versions |
|------------|-----------|----------|------------------|
| Rainbow Six 3 | `BuildName.R6RS` | PC | 132/001 |
| Rainbow Six Vegas | `BuildName.R6Vegas` | PC | 391/001 |
| Rainbow Six Vegas 2 | `BuildName.R6Vegas` | PC | 393/001 |

Sources: [Test/upk/Builds/PackageTests.cs:193-200](), [CHANGELOG.md:83-84]()

### Unreal Engine 3 (2006-2015)

#### Major Commercial Titles

| Game Title | BuildName | Platform | Package Versions | Notes |
|------------|-----------|----------|------------------|-------|
| Gears of War | `BuildName.GoW1` | PC | 369-490 | G4WLive |
| Gears of War 2 | `BuildName.GoW2` | Console | 512 | Xbox 360 |
| Gears of War 3 | `BuildName.GoW3` | Console | 785-846 | Xbox 360 |
| GoW Ultimate | `BuildName.GoWUE` | PC | 860-868 | Win10/Steam |
| UT3 | `BuildName.UT3` | PC | 512-610 | Standard UE3 |
| Mass Effect LE | `BuildName.ME_LE` | PC | 846/xxx | Remastered |
| Mirror's Edge | `BuildName.MirrorsEdge` | PC | 536/043 | |
| MoH: Airborne | `BuildName.MoHA` | PC | 421 | |
| Medal of Honor (2010) | `BuildName.MoH` | PC | 581/058 | |

Sources: [Test/upk/Builds/PackageTests.cs:133-164](), [CHANGELOG.md:109]()

#### Borderlands Series (Willow Branch)

The Borderlands series uses a custom Willow engine branch with attribute property types.

```mermaid
graph TB
    WillowBranch["EngineBranchWillow"]
    
    subgraph Games["Games Using Willow Branch"]
        BL1["Borderlands<br/>BuildName.Borderlands"]
        BL1E["Borderlands GOTYE<br/>BuildName.Borderlands_GOTYE"]
        BL2["Borderlands 2<br/>BuildName.Borderlands2"]
        BL2VR["Borderlands 2 VR<br/>BuildName.Borderlands2"]
        BB["Battleborn<br/>BuildName.Battleborn"]
        ACM["Aliens Colonial Marines<br/>BuildName.ACM"]
    end
    
    subgraph CustomFeatures["Custom Features"]
        AttrProps["Attribute Property Types"]
        CustomTokens["Custom Tokens"]
        
        subgraph PropertyTypes["Custom Property Types"]
            ByteAttr["ByteAttributeProperty"]
            FloatAttr["FloatAttributeProperty"]
            IntAttr["IntAttributeProperty"]
        end
        
        subgraph Tokens["Custom Tokens"]
            AttrVar["AttributeVariableToken<br/>Opcode: 0x59-0x5E"]
            LetAttr["LetAttributeToken<br/>Opcode: 0x5A-0x5F"]
        end
    end
    
    WillowBranch --> BL1
    WillowBranch --> BL1E
    WillowBranch --> BL2
    WillowBranch --> BL2VR
    WillowBranch --> BB
    WillowBranch --> ACM
    
    WillowBranch --> AttrProps
    WillowBranch --> CustomTokens
    
    AttrProps --> ByteAttr
    AttrProps --> FloatAttr
    AttrProps --> IntAttr
    
    CustomTokens --> AttrVar
    CustomTokens --> LetAttr
```

| Game Title | BuildName | Platform | Package Versions | Custom Features |
|------------|-----------|----------|------------------|----------------|
| Borderlands | `BuildName.Borderlands` | PC | 584/056 | AttributeVariable (0x59), LetAttribute (0x5A) |
| Borderlands GOTYE | `BuildName.Borderlands_GOTYE` | PC | 845/181 | AttributeVariable (0x5B), LetAttribute (0x5C) |
| Borderlands 2 | `BuildName.Borderlands2` | PC | 832/174 | Attribute properties, typed locals (0x4C-0x50), tokens (0x5E-0x5F) |
| Borderlands 2 VR | `BuildName.Borderlands2` | PC | 832/174 | Same as BL2 |
| Borderlands Legends | `BuildName.Default` | Console | 845/181 | Mobile variant |
| Battleborn | `BuildName.Battleborn` | PC | 868/026 | All BL2 features + ScriptConversionConst (0x5B) |
| Aliens Colonial Marines | `BuildName.ACM` | PC | 828/174 | BL2 variant |

**Code Implementation:**
- `EngineBranchWillow` class [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()
- Custom property registration [src/Branch/UE3/Willow/EngineBranchWillow.cs:27-35]()
- Token map setup [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90]()
- `ScriptConversionConstToken` implementation [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69]()

Sources: [Test/upk/Builds/PackageTests.cs:81-104](), [CHANGELOG.md:51-52](), [CHANGELOG.md:127-128](), [CHANGELOG.md:158]()

#### Batman Series (Custom Branch)

Batman games use heavily modified UE3 with custom property types and serialization.

| Game Title | BuildName | Platform | Package Versions | UDK Base | Notes |
|------------|-----------|----------|------------------|----------|-------|
| Arkham Asylum | `BuildName.Batman1` | PC | 805/089 | UDK-2011-01 | Custom properties |
| Arkham City | `BuildName.Batman2` | PC | 805/101 | UDK-2011-01 | NetIndex serialization |
| Arkham Origins | `BuildName.Batman3` | PC | 805/103 | UDK-2011-01 | Extended flags |
| Arkham Knight | `BuildName.Batman4` | PC | 863/181 | UDK-2012+ | Full property support |

**Custom Property Types:** `RotatorProperty`, `ObjectNCRProperty` (ComponentProperty), `GuidProperty`, `InterfaceProperty`, `StructProperty` with in-package struct references.

**Special Fixes:** Custom object flags [CHANGELOG.md:24](), component archetype serialization [CHANGELOG.md:26-27](), property flag mappings (version >= 101) [CHANGELOG.md:25]().

Sources: [Test/upk/Builds/PackageTests.cs:241-256](), [CHANGELOG.md:14-28](), [CHANGELOG.md:130-131]()

#### Other UE3 Titles

| Game Title | BuildName | Platform | Package Versions | Notes |
|------------|-----------|----------|------------------|-------|
| DCUO | `BuildName.DCUO` | PC | 845/001 | |
| Duke Nukem Forever | `BuildName.DNF` | PC | 868/003 | Long dev cycle |
| EndWar | `BuildName.EndWar` | PC | 511/145 | Early UE3 |
| Bulletstorm | `BuildName.Bulletstorm` | PC | 845/099 | |
| Bulletstorm FCE | `BuildName.Bulletstorm_FCE` | PC | 845/131 | Remastered |
| MKKE | `BuildName.MKKE` | PC | 573/100 | |
| RoboBlitz | `BuildName.RoboBlitz` | PC | 369/007 | Early UE3 |
| RoboHordes | `BuildName.Default` | PC | 512/001 | Early UE3 |
| Rocket League | `BuildName.RocketLeague` | PC | 868/003 | |
| Spellborn | `BuildName.Spellborn` | PC | 576/003 | |
| Stranglehold | `BuildName.Stranglehold` | PC | 369/115 | |
| Tera | `BuildName.Tera` | PC | 610/014 | Korean MMO |
| Warmonger | `BuildName.Default` | PC | 391/001 | |
| CrimeCraft | `BuildName.CrimeCraft` | PC | 491/005 | |
| Singularity | `BuildName.Singularity` | PC | 584/126 | |
| Dishonored | `BuildName.Dishonored` | PC | 804/046 | |
| Remember Me | `BuildName.RememberMe` | PC | 832/021 | |
| Hawken | `BuildName.Hawken` | PC | 860/002 | |
| A Hat in Time | `BuildName.AHIT` | PC | 860/172 | |
| Gigantic | `BuildName.Gigantic` | PC | 849/031 | UJsonNodeRoot, UMoJsonObject |
| Star Wars Commando | `BuildName.SWRepublicCommando` | PC | 142/002 | Transitional |
| Advent Rising | `BuildName.Advent` | PC | 159/000 | Transitional |
| Stargate SG-1 TA | `BuildName.SG1_TA` | PC | 159/001 | Transitional |
| Men of Valor | `BuildName.MenOfValor` | PC | 126/003 | |
| Huxley | `BuildName.Huxley` | PC | 609/061 | Korean MMO |
| Arctic Combat | `BuildName.ArcticCombat` | PC | 610/014 | |
| Sudden Attack 2 | `BuildName.SA2` | PC | 610/014 | Korean shooter |
| Vanguard: SoH | `BuildName.Vanguard` | PC | 385/001 | Fixed [CHANGELOG.md:166]() |
| Frontlines: FoW | `BuildName.Frontlines` | PC | 512/xxx | |
| Dungeon Defenders 2 | `BuildName.DD2` | PC | 687-688/111-117 | Fixed [CHANGELOG.md:165]() |

Sources: [Test/upk/Builds/PackageTests.cs:121-284](), [CHANGELOG.md:99-100](), [CHANGELOG.md:126-127](), [CHANGELOG.md:86-87]()

### UDK (Unreal Development Kit) Builds

UDK releases represent monthly snapshots of UE3 development. All listed versions have been tested to work correctly.

```mermaid
graph LR
    subgraph "UDK Timeline 2009-2015"
        UDK200911["2009-11<br/>v648"]
        UDK200912["2009-12<br/>v664"]
        UDK201005["2010-05<br/>v706"]
        UDK201006["2010-06<br/>v727"]
        UDK201007["2010-07<br/>v737"]
        UDK201008["2010-08<br/>v756"]
        UDK201009["2010-09<br/>v765"]
        UDK201010["2010-10<br/>v787"]
        UDK201011["2010-11<br/>v799"]
        UDK201012["2010-12<br/>v803"]
        UDK201101["2011-01<br/>v805"]
        UDK201102["2011-02<br/>v810"]
        UDK201104["2011-04<br/>v813"]
        UDK201106["2011-06<br/>v832"]
        UDK201107["2011-07<br/>v840"]
        UDK201108["2011-08<br/>v841"]
        UDK201205["2012-05<br/>v860"]
        UDK201207["2012-07<br/>v860"]
        UDK201211["2012-11<br/>v868"]
        UDK201302["2013-02<br/>v868"]
        UDK201307["2013-07<br/>v868"]
        UDK201402["2014-02<br/>v868"]
        UDK201502["2015-02<br/>v868"]
    end
    
    UDK200911 --> UDK200912 --> UDK201005 --> UDK201006 --> UDK201007
    UDK201007 --> UDK201008 --> UDK201009 --> UDK201010 --> UDK201011
    UDK201011 --> UDK201012 --> UDK201101 --> UDK201102 --> UDK201104
    UDK201104 --> UDK201106 --> UDK201107 --> UDK201108 --> UDK201205
    UDK201205 --> UDK201207 --> UDK201211 --> UDK201302 --> UDK201307
    UDK201307 --> UDK201402 --> UDK201502
```

**Games Built on UDK:**
- **UDK-2009-11 (v648):** The Ball
- **UDK-2010-05 (v706):** The Ball (Updated)
- **UDK-2010-06 (v727):** BioShock Infinite (heavily modified)
- **UDK-2011-01 (v805):** Rock of Ages, Tribes (Modified), Batman Asylum (heavily modified)
- **UDK-2011-02 (v810):** Sanctum
- **UDK-2011-06 (v832):** Remember Me (Modified), Borderlands 2 (heavily modified), Quantum (Modified)
- **UDK-2011-08 (v841):** FoxGame
- **UDK-2012-05 (v860):** PainKillerHD
- **UDK-2012-07 (v860):** Chivalry: Medieval Warfare, Hawken (Modified)

**Package Format Stability:** UDK versions 2011-03, 2011-05, 2011-09 through 2012-04, and 2012-06 had no package format changes from their predecessor versions.

Sources: [Test/upk/Builds/PackageTests.cs:470-578]()

### Unreal Engine 4 (2014+)

Early UE4 support is limited to basic package structure and .uasset file format.

| Package Format | Support Level | Notes |
|----------------|---------------|-------|
| .uasset | Basic | Header and table deserialization only |
| .uexp | Partial | Bulk data companion files |
| Early UE4 builds | Limited | Package versions 500+ [CHANGELOG.md:60]() |

**Known Limitations:** Full object deserialization and decompilation are not supported for UE4 packages. The library can read package metadata and object tables but cannot fully deserialize or decompile UE4 bytecode.

Sources: [CHANGELOG.md:60](), [CHANGELOG.md:176]()

---

## Platform Support

### Detected Platforms

The `BuildPlatform` enum identifies the target platform for cooked packages:

| Platform | Code Symbol | Detection Method |
|----------|-------------|------------------|
| PC | `BuildPlatform.PC` | CookerPlatform tag |
| Console | `BuildPlatform.Console` | CookerPlatform tag |
| Mobile | `BuildPlatform.Mobile` | CookerPlatform tag |
| Undetermined | `BuildPlatform.Undetermined` | No platform tag |

**Platform-Specific Notes:**
- Console packages (Xbox 360, PS3) may use big-endian byte ordering
- Mobile packages (iOS, Android) may have stripped bytecode
- PC packages are most commonly tested and fully supported

Sources: [Test/upk/Builds/PackageTests.cs:83](), [Test/upk/Builds/PackageTests.cs:139]()

---

## Version Detection Code Mapping

### Key Code Entities

```mermaid
graph TB
    subgraph "Package File"
        FileStream["Package File<br/>.upk, .u, .uasset"]
        Summary["PackageFileSummary"]
        VersionField["Summary.Version<br/>(uint16)"]
        LicenseeField["Summary.LicenseeVersion<br/>(uint16)"]
    end
    
    subgraph "Build Identification"
        BuildNameEnum["BuildName enum<br/>~100 values"]
        BuildAttr["BuildAttribute<br/>[version, licensee]"]
        BuildGen["BuildGeneration enum"]
        BuildPlat["BuildPlatform enum"]
    end
    
    subgraph "Package Object"
        Package["UnrealPackage"]
        BuildProp["UnrealPackage.Build<br/>GameBuild struct"]
        BuildTarget["UnrealPackage.BuildTarget<br/>forced override"]
    end
    
    subgraph "Configuration"
        Branch["EngineBranch subclass"]
        DefaultBr["DefaultEngineBranch"]
        WillowBr["EngineBranchWillow"]
        VengBr["EngineBranchVengeance"]
    end
    
    FileStream --> Summary
    Summary --> VersionField
    Summary --> LicenseeField
    
    VersionField --> BuildAttr
    LicenseeField --> BuildAttr
    BuildAttr --> BuildNameEnum
    
    BuildNameEnum --> BuildGen
    BuildNameEnum --> BuildPlat
    
    Package --> BuildProp
    Package --> BuildTarget
    BuildTarget -.override.-> BuildNameEnum
    
    BuildProp --> BuildNameEnum
    BuildNameEnum --> Branch
    Branch --> DefaultBr
    Branch --> WillowBr
    Branch --> VengBr
```

**Code References:**
- `PackageFileSummary` structure contains `Version` and `LicenseeVersion` fields
- `UnrealPackage.Build` property of type `GameBuild` struct holds detected identity
- `UnrealPackage.BuildTarget` allows manual `BuildName` override [Test/upk/Builds/PackageTests.cs:335]()
- `BuildAttribute` decorator on `BuildName` enum values specifies version ranges
- `EngineBranch.SetupPackage()` configures deserialization based on detected build

Sources: [Test/upk/Builds/PackageTests.cs:332-359](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:17-35]()

---

## Testing Infrastructure

### Test Coverage

The test suite validates package loading across all supported games using real game packages stored in an external directory configured via the `UEGamesTestDirectory` environment variable.

**Test Organization:**
- `TestPackages()` method validates general game packages [Test/upk/Builds/PackageTests.cs:285-379]()
- `TestUDKPackages()` method validates UDK-specific builds [Test/upk/Builds/PackageTests.cs:568-578]()
- Each test uses `DataRow` attributes to specify expected build detection results

**Test Assets:**
- Synthetic test packages: `TestUC1.u`, `TestUC2.u`, `TestUC3.u` [Test/Eliot.UELib.Test.csproj:44-52]()
- Real game packages from 40+ games across all engine generations

**Validation Steps:**
1. Load package with optional forced `BuildTarget` [Test/upk/Builds/PackageTests.cs:333-336]()
2. Verify detected `BuildName` matches expected value [Test/upk/Builds/PackageTests.cs:341-349]()
3. Verify detected `BuildPlatform` if specified [Test/upk/Builds/PackageTests.cs:351-359]()
4. Initialize package and construct object hierarchy [Test/upk/Builds/PackageTests.cs:385-386]()
5. Load and deserialize all export objects [Test/upk/Builds/PackageTests.cs:439-446]()
6. Deserialize bytecode for UStruct objects [Test/upk/Builds/PackageTests.cs:421-436]()

Sources: [Test/upk/Builds/PackageTests.cs:1-580](), [Test/Eliot.UELib.Test.csproj:1-70]()

---

## Adding New Game Support

When adding support for a new game, the following steps are typically required:

1. **Identify Package Versions:** Extract `Version` and `LicenseeVersion` from package headers
2. **Add BuildName Entry:** Add new enum value to `BuildName` with appropriate `BuildAttribute`
3. **Test Package Loading:** Add `DataRow` test case to `PackageTests.cs`
4. **Create Engine Branch (if needed):** Subclass `EngineBranch` for significant variations
5. **Map Custom Tokens (if needed):** Override `BuildTokenMap()` for game-specific bytecode
6. **Map Custom Flags (if needed):** Override flag setup methods for non-standard flag positions
7. **Register Custom Classes (if needed):** Register custom property types in `PostDeserializePackage()`

**Recent Additions (from CHANGELOG):**
- Sudden Attack 2 [CHANGELOG.md:10]()
- Arctic Combat [CHANGELOG.md:11]()
- Battleborn improvements [CHANGELOG.md:13]()
- Batman series property support [CHANGELOG.md:14-28]()
- Gears of War: Ultimate Edition [CHANGELOG.md:38]()
- Mass Effect: Legendary Edition [CHANGELOG.md:109]()
- Huxley [CHANGELOG.md:50]()

Sources: [CHANGELOG.md:1-212](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UEnumDecompiler.cs](src/Core/Classes/UEnumDecompiler.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UMetaData.cs](src/Core/Classes/UMetaData.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Classes/UTextBufferDecompiler.cs](src/Core/Classes/UTextBufferDecompiler.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Core/Tables/UImportTableItem.cs](src/Core/Tables/UImportTableItem.cs)
- [src/Core/Tables/UNameTableItem.cs](src/Core/Tables/UNameTableItem.cs)
- [src/Core/Tables/UObjectTableItem.cs](src/Core/Tables/UObjectTableItem.cs)
- [src/Core/Tables/UTableItem.cs](src/Core/Tables/UTableItem.cs)
- [src/Core/Types/UArray.cs](src/Core/Types/UArray.cs)
- [src/Core/Types/UName.cs](src/Core/Types/UName.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/Engine/Classes/UFont.cs](src/Engine/Classes/UFont.cs)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



## Purpose and Scope

This page describes the fundamental architectural design of UELib, focusing on the core systems that enable parsing, deserializing, and representing Unreal Engine package files. This includes the central package coordinator, the table-based object model, the object hierarchy, and the version detection system.

For detailed information about specific subsystems, see:
- Package loading and initialization: [Package Loading System](#2.1)
- Object type hierarchy and relationships: [Object Model and Hierarchy](#2.2)  
- Table structure internals: [Table Structures](#2.3)

## Three-Layer Architecture

UELib is organized into three distinct architectural layers that work together to transform binary package data into structured, human-readable representations:

```mermaid
graph TB
    subgraph "Layer 1: Deserialization"
        PackageFile["Binary Package File<br/>.upk, .u, .uasset"]
        UnrealPackage["UnrealPackage<br/>Central coordinator"]
        Stream["UPackageStream<br/>Binary I/O"]
        Tables["Table Structures<br/>Names, Imports, Exports"]
        Objects["UObject Instances<br/>Deserialized data"]
    end
    
    subgraph "Layer 2: Decompilation"
        Decompilers["Object Decompilers<br/>UClass, UFunction, UProperty"]
        ByteCode["ByteCode Decompiler<br/>UByteCodeDecompiler"]
        Output["UnrealScript Source<br/>.uc files"]
    end
    
    subgraph "Layer 3: Infrastructure"
        GameBuild["GameBuild System<br/>Version detection"]
        EngineBranch["EngineBranch<br/>Game-specific behavior"]
        UnrealFlags["UnrealFlags<br/>Version-agnostic mappings"]
    end
    
    PackageFile --> Stream
    Stream --> UnrealPackage
    UnrealPackage --> Tables
    Tables --> Objects
    
    Objects --> Decompilers
    Objects --> ByteCode
    Decompilers --> Output
    ByteCode --> Output
    
    UnrealPackage --> GameBuild
    GameBuild --> EngineBranch
    EngineBranch --> UnrealFlags
```

**Layer 1: Deserialization** - Reads binary package data and constructs in-memory object representations. The `UnrealPackage` class coordinates reading from `UPackageStream`, parsing table structures (`UNameTableItem`, `UExportTableItem`, `UImportTableItem`), and instantiating `UObject` instances.

**Layer 2: Decompilation** - Transforms deserialized objects back into human-readable UnrealScript source code. Each object type implements decompilation logic (e.g., `UClass.Decompile()`, `UFunction.Decompile()`), with bytecode handled by `UByteCodeDecompiler`.

**Layer 3: Infrastructure** - Provides cross-cutting concerns including version detection (`GameBuild`), game-specific customizations (`EngineBranch`), and version-agnostic flag handling (`UnrealFlags`).

Sources: [src/UnrealPackage.cs:86-1089](), [src/UnrealStream.cs:18-82](), [README.md:1-70]()

## Central Package Coordinator

The `UnrealPackage` class serves as the primary coordinator for all package operations. It maintains references to all critical subsystems and orchestrates the package loading lifecycle.

```mermaid
graph TB
    UnrealPackage["UnrealPackage"]
    
    subgraph "Core References"
        Stream["UPackageStream<br/>Stream property"]
        Summary["PackageFileSummary<br/>Version & metadata"]
        Build["GameBuild<br/>Build property"]
        Branch["EngineBranch<br/>Branch property"]
    end
    
    subgraph "Table Collections"
        Names["Names: List&lt;UNameTableItem&gt;<br/>String pool"]
        Imports["Imports: List&lt;UImportTableItem&gt;<br/>External references"]
        Exports["Exports: List&lt;UExportTableItem&gt;<br/>Package-defined objects"]
    end
    
    subgraph "Object Access"
        Objects["Objects: UObject[]<br/>Instantiated objects"]
        IndexToObject["IndexToObject(int)<br/>Unified indexing"]
    end
    
    UnrealPackage --> Stream
    UnrealPackage --> Summary
    UnrealPackage --> Build
    UnrealPackage --> Branch
    
    UnrealPackage --> Names
    UnrealPackage --> Imports
    UnrealPackage --> Exports
    
    UnrealPackage --> Objects
    UnrealPackage --> IndexToObject
    
    IndexToObject --> Imports
    IndexToObject --> Exports
```

Key responsibilities of `UnrealPackage`:

| Responsibility | Implementation | Key Methods |
|---------------|----------------|-------------|
| Stream Management | Owns `UPackageStream` for file I/O | `Stream` property |
| Metadata Storage | Maintains `PackageFileSummary` with version info | `Summary` property |
| Table Management | Stores Names, Imports, Exports tables | `Names`, `Imports`, `Exports` |
| Object Instantiation | Creates and caches `UObject` instances | `ConstructObjects()` |
| Unified Indexing | Provides consistent object lookup by index | `IndexToObject()` |
| Build Detection | Identifies game/engine version | `Build` property |
| Branch Configuration | Applies game-specific customizations | `Branch` property |

The package follows a two-phase initialization pattern:

1. **Header Phase** ([src/UnrealPackage.cs:1090-1250]()) - Reads file signature, version numbers, and table metadata
2. **Object Phase** ([src/UnrealPackage.cs:1251-1450]()) - Deserializes tables and constructs object instances

Sources: [src/UnrealPackage.cs:86-150](), [src/UnrealPackage.cs:1090-1450]()

## Table-Based Object Model

UELib uses a table-driven architecture where objects are referenced indirectly through indices rather than direct pointers. This mirrors Unreal Engine's package format and enables lazy loading, serialization, and cross-package references.

### The Three Core Tables

```mermaid
graph TB
    subgraph "Name Table"
        NameTable["List&lt;UNameTableItem&gt;<br/>Index 0-N"]
        NameEntry["UNameTableItem<br/>Name: string<br/>Flags: ulong"]
    end
    
    subgraph "Import Table"
        ImportTable["List&lt;UImportTableItem&gt;<br/>Negative indices (-1 to -N)"]
        ImportEntry["UImportTableItem<br/>ClassPackageName: UName<br/>ClassName: UName<br/>ObjectName: UName<br/>OuterIndex: int"]
    end
    
    subgraph "Export Table"
        ExportTable["List&lt;UExportTableItem&gt;<br/>Positive indices (1 to N)"]
        ExportEntry["UExportTableItem<br/>ClassIndex: int<br/>SuperIndex: int<br/>ObjectName: UName<br/>OuterIndex: int<br/>SerialOffset: int<br/>SerialSize: int"]
    end
    
    subgraph "Object Layer"
        UObject["UObject<br/>Name: UName<br/>Class: UClass<br/>Outer: UObject<br/>Table: UObjectTableItem"]
    end
    
    NameTable --> NameEntry
    ImportTable --> ImportEntry
    ExportTable --> ExportEntry
    
    ImportEntry -.references.-> NameTable
    ExportEntry -.references.-> NameTable
    
    ImportEntry -.OuterIndex.-> ImportTable
    ImportEntry -.OuterIndex.-> ExportTable
    
    ExportEntry -.ClassIndex.-> ImportTable
    ExportEntry -.ClassIndex.-> ExportTable
    ExportEntry -.SuperIndex.-> ExportTable
    ExportEntry -.OuterIndex.-> ExportTable
    
    UObject --> ExportEntry
    UObject --> ImportEntry
```

**Name Table** (`List<UNameTableItem>`) - A string pool containing all unique strings used in the package. Accessed by zero-based index. Each entry includes the string text and optional flags for loading behavior.

**Import Table** (`List<UImportTableItem>`) - Describes objects defined in external packages. Uses negative indices (-1, -2, ..., -N) for identification. Each entry specifies the class name, object name, and outer object, enabling the runtime to resolve external dependencies.

**Export Table** (`List<UExportTableItem>`) - Describes objects defined within this package. Uses positive indices (1, 2, ..., N) for identification. Each entry includes class/super references, serialization offset/size, and object flags.

### Unified Index System

The `UPackageIndex` type provides a unified indexing scheme:

```
Index Value     | Meaning                  | Resolved To
----------------|--------------------------|------------------
0               | None (null reference)    | null
Positive (1-N)  | Export table entry       | UExportTableItem
Negative (-1 to -N) | Import table entry   | UImportTableItem
```

This is implemented by `UnrealPackage.IndexToObject()` and `UnrealPackage.IndexToObjectResource()` methods.

Sources: [src/Core/Tables/UNameTableItem.cs:1-133](), [src/Core/Tables/UImportTableItem.cs:1-82](), [src/Core/Tables/UExportTableItem.cs:1-400](), [src/UnrealPackage.cs:1500-1600]()

## Object Hierarchy

All deserialized objects inherit from `UObject`, which provides core functionality for naming, packaging, serialization, and reflection. The hierarchy is designed to mirror Unreal Engine's C++ class structure.

### Core Class Hierarchy

```mermaid
graph TB
    UObject["UObject<br/>Base class<br/>Name, Package, Outer, Class<br/>ObjectFlags, Properties"]
    
    UField["UField : UObject<br/>Named members<br/>NextField, Super"]
    
    UStruct["UStruct : UField<br/>Container + bytecode<br/>Children, ScriptText, ByteScript<br/>Line, TextPos"]
    
    UFunction["UFunction : UStruct<br/>Callable method<br/>FunctionFlags, NativeToken<br/>RepOffset, OperPrecedence"]
    
    UState["UState : UStruct<br/>Behavior state<br/>StateFlags, ProbeMask<br/>FuncMap, LabelTableOffset"]
    
    UClass["UClass : UState<br/>Type definition<br/>ClassFlags, Within, ConfigName<br/>Dependencies, Implements"]
    
    UProperty["UProperty : UField<br/>Variable/parameter<br/>PropertyFlags, ArrayDim<br/>CategoryName, RepOffset"]
    
    UEnum["UEnum : UField<br/>Enumeration<br/>Names: List&lt;UName&gt;"]
    
    UConst["UConst : UField<br/>Constant<br/>Value: string"]
    
    UScriptStruct["UScriptStruct : UStruct<br/>Plain struct<br/>StructFlags"]
    
    UObject --> UField
    UField --> UStruct
    UField --> UProperty
    UField --> UEnum
    UField --> UConst
    
    UStruct --> UFunction
    UStruct --> UState
    UStruct --> UScriptStruct
    
    UState --> UClass
    
    UClass -.Children.-> UField
    UClass -.Functions.-> UFunction
    UClass -.Properties.-> UProperty
    UClass -.States.-> UState
```

### Key Class Responsibilities

| Class | Purpose | Key Members | File Reference |
|-------|---------|-------------|----------------|
| `UObject` | Base for all objects | `Name`, `Outer`, `Class`, `ObjectFlags`, `Properties` | [src/Core/Classes/UObject.cs:21-150]() |
| `UField` | Named type members | `NextField`, `Super` | [src/Core/Classes/UField.cs:1-100]() |
| `UStruct` | Container with code | `Children`, `ScriptText`, `ByteCodeManager`, `ScriptOffset` | [src/Core/Classes/UStruct.cs:17-72]() |
| `UClass` | Type definition | `ClassFlags`, `Within`, `ConfigName`, `Implements` | [src/Core/Classes/UClass.cs:13-60]() |
| `UFunction` | Callable method | `FunctionFlags`, `NativeToken`, `RepOffset` | [src/Core/Classes/UFunction.cs:13-32]() |
| `UProperty` | Variable/parameter | `PropertyFlags`, `ArrayDim`, `ElementSize`, `CategoryName` | [src/Core/Classes/Props/UProperty.cs:13-52]() |
| `UEnum` | Enumeration | `Names` (list of enum values) | [src/Core/Classes/UEnum.cs:1-50]() |
| `UState` | Behavior state | `StateFlags`, `ProbeMask`, `FuncMap` | [src/Core/Classes/UState.cs:18-50]() |

### Child Field Linking

Objects that can contain child members (UStruct, UClass, UState) maintain a linked list via `NextField`:

```
UClass → Children (UField)
           ↓
         UProperty → NextField (UProperty) → NextField (UProperty)
           ↓
         UFunction → NextField (UFunction)
           ↓
         UEnum → NextField (null)
```

This is implemented by the `UField.NextField` property and can be traversed using `UStruct.EnumerateFields<T>()`.

Sources: [src/Core/Classes/UObject.cs:21-150](), [src/Core/Classes/UField.cs:1-100](), [src/Core/Classes/UStruct.cs:17-300](), [src/Core/Classes/UClass.cs:13-200]()

## Version Detection and GameBuild System

UELib supports hundreds of games across four major Unreal Engine generations (UE1-UE4), each with unique serialization formats. The `GameBuild` system identifies the specific game/engine version and configures the appropriate deserialization behavior.

### Build Detection Flow

```mermaid
graph TD
    FileLoad["Load Package File"]
    ReadHeader["Read PackageFileSummary<br/>Version & LicenseeVersion"]
    
    AutoDetect{"Auto-detect<br/>GameBuild?"}
    
    MatchAttrs["Match BuildAttribute<br/>Scan all BuildName enum values"]
    CheckRange["Check Version Range<br/>MinVersion ≤ V ≤ MaxVersion<br/>MinLicensee ≤ L ≤ MaxLicensee"]
    MatchGen["Match BuildGeneration<br/>UE1, UE2, UE2.5, UE3, UE4"]
    
    SelectBranch["Select EngineBranch<br/>BuildEngineBranchAttribute"]
    
    ConfigBranch["Configure Branch<br/>SetupTokenMap()<br/>SetupFlagMappings()"]
    
    Ready["GameBuild Configured<br/>Ready for Deserialization"]
    
    FileLoad --> ReadHeader
    ReadHeader --> AutoDetect
    
    AutoDetect -->|Yes| MatchAttrs
    AutoDetect -->|Manual BuildTarget| SelectBranch
    
    MatchAttrs --> CheckRange
    CheckRange --> MatchGen
    MatchGen --> SelectBranch
    
    SelectBranch --> ConfigBranch
    ConfigBranch --> Ready
```

### GameBuild Components

The `GameBuild` system consists of several interconnected types defined in [src/UnrealPackage.cs:108-1000]():

**`BuildName` enum** - Enumeration of ~100 supported games and engine variants (e.g., `UT`, `Borderlands2`, `Batman1`, `ME3`)

**`BuildGeneration` enum** - High-level engine generation classification (e.g., `UE1`, `UE2`, `UE2_5`, `UE3`, `UE4`, `Vengeance`, `SFX`)

**`BuildAttribute`** - Declarative attribute on `BuildName` values specifying version ranges:
```csharp
[Build(minVersion, maxVersion, minLicensee, maxLicensee, generation)]
```

**`BuildEngineBranchAttribute`** - Specifies the `EngineBranch` subclass to use for game-specific behavior:
```csharp
[BuildEngineBranch(typeof(EngineBranchWillow))]
Borderlands2
```

**`OverridePackageVersionAttribute`** - Forces a fixed version for packages that misreport their version:
```csharp
[OverridePackageVersion(832)]
Borderlands_GOTYE
```

### Version Range Matching

The auto-detection algorithm (UnrealPackage constructor) iterates all `BuildName` enum values and checks their `BuildAttribute` constraints:

1. Extract `Version` and `LicenseeVersion` from `PackageFileSummary`
2. For each `BuildName` field, get all `BuildAttribute` instances
3. Check if version falls within attribute's range:
   - `Version >= MinVersion && Version <= MaxVersion`
   - `LicenseeVersion >= MinLicensee && LicenseeVersion <= MaxLicensee`
4. If match found, assign `Package.Build` and instantiate corresponding `EngineBranch`
5. If no match, default to standard build for that generation

This pattern allows a single codebase to handle packages from 1998 (Unreal Engine 1) through 2015+ (early Unreal Engine 4) with minimal runtime branching.

Sources: [src/UnrealPackage.cs:108-1000](), [src/UnrealBuild.cs:1-179](), [src/Branch/PackageObjectLegacyVersion.cs:1-362]()

## Binary I/O Stream System

UELib uses a layered stream architecture to handle the complexities of reading and writing Unreal package files, including compact integer encoding, endianness variations, and encryption.

```mermaid
graph TB
    subgraph "Stream Hierarchy"
        IUnrealStream["IUnrealStream<br/>Common interface"]
        
        UPackageStream["UPackageStream<br/>Package-level stream<br/>File I/O + decoder"]
        
        UObjectStream["UObjectStream<br/>Object-level stream<br/>Scoped to object buffer"]
        
        UObjectRecordStream["UObjectRecordStream<br/>Recording stream<br/>Tracks binary metadata"]
    end
    
    subgraph "Reader/Writer"
        UnrealReader["UnrealReader<br/>Deserialization primitives<br/>ReadIndex(), ReadName()<br/>ReadString()"]
        
        UnrealWriter["UnrealWriter<br/>Serialization primitives<br/>WriteIndex(), WriteName()<br/>WriteString()"]
    end
    
    subgraph "Support"
        IBufferDecoder["IBufferDecoder<br/>Encryption/XOR"]
        
        BinaryMetaData["BinaryMetaData<br/>Offset tracking"]
    end
    
    IUnrealStream --> UPackageStream
    IUnrealStream --> UObjectStream
    UObjectStream --> UObjectRecordStream
    
    UPackageStream --> UnrealReader
    UPackageStream --> UnrealWriter
    
    UPackageStream -.optional.-> IBufferDecoder
    UObjectRecordStream --> BinaryMetaData
```

### Stream Types

**`IUnrealStream`** ([src/UnrealStream.cs:28-81]()) - Common interface providing version-aware serialization. Exposes `Package`, `Version`, `LicenseeVersion`, `UE4Version`, and position management.

**`UPackageStream`** - Top-level stream wrapping the file handle. Owned by `UnrealPackage.Stream`. Supports optional `IBufferDecoder` for encrypted packages (e.g., Rocket League).

**`UObjectStream`** - Scoped stream for reading/writing a single object's serialized data. Created from a byte buffer extracted from the package stream at the object's `SerialOffset`. Used during `UObject.Load()`.

**`UObjectRecordStream`** - Debugging subclass that records all read operations to `BinaryMetaData`, enabling inspection of exactly which bytes correspond to which object members.

### Compact Index Encoding

Unreal packages prior to version ~178 use compact integer encoding for indices to reduce file size. The encoding scheme uses 1-5 bytes depending on the magnitude:

| Byte Count | Value Range |
|------------|-------------|
| 1 byte | 0 to 63 |
| 2 bytes | 64 to 16,383 |
| 3 bytes | 16,384 to 2,097,151 |
| 4 bytes | 2,097,152 to 268,435,455 |
| 5 bytes | > 268,435,455 |

Implementation: [src/UnrealStream.cs:419-477]()

### Version-Aware Primitives

`UnrealReader` and `UnrealWriter` provide version-aware methods that automatically handle format variations:

- **`ReadName()` / `WriteName(UName)`** - Handles name table index + optional number suffix (added in version 343)
- **`ReadIndex()` / `WriteIndex(int)`** - Switches between compact encoding (< v178) and Int32 (≥ v178)
- **`ReadString()` / `WriteString(string)`** - Handles ANSI vs Unicode strings with length prefix
- **`ReadObject<T>()` / `WriteObject<T>(T)`** - Reads/writes object indices and resolves to object instances

Sources: [src/UnrealStream.cs:18-850](), [src/UnrealPackage.cs:1850-2100]()

## Summary

UELib's core architecture is built around five key principles:

1. **Table-Based Indirection** - Objects are referenced by index, enabling lazy loading and cross-package references
2. **Hierarchical Object Model** - All objects inherit from `UObject`, with specialized types (UStruct, UClass, UProperty) mirroring Unreal Engine's type system
3. **Central Coordination** - `UnrealPackage` orchestrates all subsystems and provides unified object access
4. **Version Adaptation** - The `GameBuild` and `EngineBranch` systems detect and adapt to hundreds of game/engine variations
5. **Layered Streams** - Binary I/O is abstracted through version-aware stream primitives that handle encoding variations

This architecture enables UELib to parse packages from across 17 years of Unreal Engine evolution (1998-2015+) with a single codebase, supporting UnrealScript decompilation, asset extraction, and package inspection.

Sources: [src/UnrealPackage.cs:86-2500](), [src/Core/Classes/UObject.cs:21-700](), [src/UnrealStream.cs:18-850]()

---

# Page: Package Loading System

# Package Loading System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



## Purpose and Scope

The Package Loading System is the core subsystem responsible for reading, parsing, and initializing Unreal Engine package files (`.upk`, `.u`, `.uasset`, etc.) into memory. This system handles the complete lifecycle from raw file bytes to a fully navigable object hierarchy, including:

- Opening and validating package file streams
- Deserializing package metadata and file structure
- Detecting game/engine version and configuring version-specific behavior
- Reading lookup tables (names, imports, exports)
- Constructing and deserializing object instances

For information about how objects are subsequently decompiled to UnrealScript, see [Decompilation System](#4). For details on version-specific customizations, see [Game-Specific Support](#5).

---

## Architecture Overview

The package loading system is built around three core components that work together to transform binary package data into a navigable object model:

| Component | Primary Class | Responsibility |
|-----------|---------------|----------------|
| **Package Coordinator** | `UnrealPackage` | Central orchestrator, holds tables and metadata |
| **Stream Layer** | `UPackageStream`, `UnrealReader` | Binary I/O and data deserialization |
| **Build Configuration** | `GameBuild`, `EngineBranch` | Version detection and behavior customization |

```mermaid
graph TB
    User["Client Code"]
    Loader["UnrealLoader.LoadPackage()"]
    Package["UnrealPackage"]
    Stream["UPackageStream"]
    Summary["PackageFileSummary"]
    Build["GameBuild System"]
    Branch["EngineBranch"]
    
    NameTable["Name Table<br/>(UNameTableItem[])"]
    ImportTable["Import Table<br/>(UImportTableItem[])"]
    ExportTable["Export Table<br/>(UExportTableItem[])"]
    
    Objects["UObject Instances"]
    
    User --> Loader
    Loader --> Package
    Package --> Stream
    Stream --> Summary
    Summary --> Build
    Build --> Branch
    Branch --> Package
    
    Package --> NameTable
    Package --> ImportTable
    Package --> ExportTable
    
    Package --> Objects
    
    ExportTable --> Objects
    
    style Package fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Build fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Package Loading System Architecture**

The `UnrealPackage` class acts as the root container, coordinating all other subsystems. It maintains references to the stream, tables, and instantiated objects, while delegating version-specific behavior to an `EngineBranch` instance.

Sources: [src/UnrealPackage.cs:86-106](), [src/UnrealStream.cs:18-81](), [README.md:34-66]()

---

## Package Loading Pipeline

The loading process follows a strict multi-phase pipeline where each phase depends on the successful completion of prior phases:

```mermaid
flowchart TD
    Start["Package File Path"] --> Open["UnrealLoader.LoadPackage()"]
    
    Open --> CreateStream["Create UPackageStream<br/>Open FileStream"]
    CreateStream --> ReadSig["Read & Validate Signature<br/>(0x9E2A83C1)"]
    ReadSig --> ReadHeader["Deserialize PackageFileSummary<br/>Version, offsets, counts"]
    
    ReadHeader --> DetectBuild{"Auto-detect GameBuild?"}
    DetectBuild -->|"Match BuildAttribute"| FindBuild["Search GameBuild.BuildName<br/>by Version + LicenseeVersion"]
    DetectBuild -->|"Manual override"| UseBuild["Use BuildTarget parameter"]
    
    FindBuild --> ConfigureBranch["Configure EngineBranch<br/>Set flag maps, token maps"]
    UseBuild --> ConfigureBranch
    
    ConfigureBranch --> ReadNames["Read Name Table<br/>Seek to NameOffset, read NameCount"]
    ReadNames --> ReadImports["Read Import Table<br/>Seek to ImportOffset, read ImportCount"]
    ReadImports --> ReadExports["Read Export Table<br/>Seek to ExportOffset, read ExportCount"]
    
    ReadExports --> PackageReady["UnrealPackage Instance Ready<br/>Stream open, tables populated"]
    
    PackageReady --> UserInit{"User calls<br/>InitializePackage()?"}
    UserInit -->|"Yes"| ConstructObjects["Construct UObject instances<br/>Register in Objects array"]
    UserInit -->|"No"| End["Package available for queries"]
    
    ConstructObjects --> LoadLoop{"Load all exports?"}
    LoadLoop -->|"For each export"| LoadObject["UObject.Load()<br/>Deserialize from SerialOffset"]
    LoadObject --> LoadLoop
    LoadLoop -->|"Complete"| End
    
    style Open fill:#f9f9f9,stroke:#333,stroke-width:3px
    style DetectBuild fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConfigureBranch fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ConstructObjects fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Package Loading Pipeline Flow**

The pipeline is divided into two major stages:
1. **Header and Metadata Phase**: Reads package structure and configures version behavior
2. **Object Initialization Phase**: Constructs and deserializes object instances (optional)

Sources: [README.md:37-46](), [src/UnrealPackage.cs:86-277]()

---

## UnrealLoader Entry Point

`UnrealLoader` provides the primary public API for loading packages. The static `LoadPackage()` method handles file stream creation and delegates to `UnrealPackage` for deserialization:

```mermaid
graph TB
    LoadPackage["UnrealLoader.LoadPackage()"]
    OpenStream["Open FileStream<br/>FileAccess parameter"]
    CreatePackage["new UnrealPackage()"]
    Deserialize["package.Deserialize()"]
    Return["Return UnrealPackage"]
    
    LoadPackage --> OpenStream
    OpenStream --> CreatePackage
    CreatePackage --> Deserialize
    Deserialize --> Return
    
    style LoadPackage fill:#f9f9f9,stroke:#333,stroke-width:3px
```

**UnrealLoader.LoadPackage() Execution**

The method signature accepts a file path and optional parameters for controlling the loading behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `path` | `string` | Absolute or relative file path to package |
| `fileAccess` | `FileAccess` | Read/Write permissions (typically `FileAccess.Read`) |
| `BuildTarget` | `GameBuild.BuildName?` | Optional: Force specific game version |

Sources: [README.md:38]()

---

## UnrealPackage Initialization

`UnrealPackage` is the central coordinator class that manages the entire package state. Upon construction, it initializes core infrastructure and prepares for header deserialization:

```mermaid
graph TB
    subgraph "UnrealPackage Structure"
        Stream["UPackageStream Stream<br/>Binary I/O wrapper"]
        Summary["PackageFileSummary Summary<br/>Header metadata"]
        Build["GameBuild Build<br/>Version identity"]
        Branch["EngineBranch Branch<br/>Behavior customization"]
        
        Names["List&lt;UNameTableItem&gt; Names"]
        Imports["List&lt;UImportTableItem&gt; Imports"]
        Exports["List&lt;UExportTableItem&gt; Exports"]
        
        Objects["List&lt;UObject&gt; Objects"]
    end
    
    Stream --> Summary
    Summary --> Build
    Build --> Branch
    
    Summary --> Names
    Summary --> Imports
    Summary --> Exports
    
    Exports --> Objects
    
    style Stream fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Build fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**UnrealPackage Core State Members**

The `UnrealPackage` class fields and their initialization sequence:

1. **File Identification**: `_FullPackageName`, `PackageName`, `PackageDirectory` (file path metadata)
2. **Stream Management**: `Stream` field initialized with `UPackageStream` wrapping the file stream
3. **Header Parsing**: `Summary` populated by deserializing `PackageFileSummary`
4. **Build Detection**: `Build` assigned through `BuildAttribute` matching or manual override
5. **Branch Configuration**: `Branch` instantiated based on `Build` identity

Sources: [src/UnrealPackage.cs:86-106](), [src/UnrealPackage.cs:108-277]()

---

## Build Detection System

Build detection is the most critical configuration step, as it determines all subsequent deserialization behavior. The system uses a sophisticated attribute-based pattern matching approach:

```mermaid
graph TB
    Summary["PackageFileSummary<br/>Version: uint<br/>LicenseeVersion: uint"]
    
    Scan["Scan GameBuild.BuildName enum<br/>for BuildAttribute matches"]
    
    subgraph "BuildAttribute Matching"
        ExactMatch["Exact Match<br/>Version == MinVersion<br/>LicenseeVersion == MinLicensee"]
        RangeMatch["Range Match<br/>MinVersion ≤ Version ≤ MaxVersion<br/>MinLicensee ≤ LicenseeVersion ≤ MaxLicensee"]
    end
    
    Found{"Match found?"}
    
    AssignBuild["Assign Build.Name<br/>Set Build.Generation<br/>Set Build.Flags"]
    
    InstantiateBranch["Instantiate EngineBranch<br/>via BuildEngineBranchAttribute"]
    
    ConfigureMaps["Configure flag maps<br/>ObjectFlags, PropertyFlags, etc."]
    ConfigureTokens["Configure token factory<br/>Bytecode opcode mappings"]
    
    Summary --> Scan
    Scan --> ExactMatch
    Scan --> RangeMatch
    ExactMatch --> Found
    RangeMatch --> Found
    
    Found -->|"Yes"| AssignBuild
    Found -->|"No"| DefaultBuild["Use BuildName.Unknown<br/>DefaultEngineBranch"]
    
    AssignBuild --> InstantiateBranch
    DefaultBuild --> InstantiateBranch
    
    InstantiateBranch --> ConfigureMaps
    InstantiateBranch --> ConfigureTokens
    
    style Scan fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Found fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Build Detection and Configuration Flow**

### BuildAttribute Pattern

Each `GameBuild.BuildName` enum value can be decorated with one or more `BuildAttribute` instances that define version ranges:

```
[Build(832, 46)]  // Exact: Version=832, LicenseeVersion=46
Borderlands2,

[Build(584, 584, 57, 58, BuildGeneration.GB)]  // Range: 584 ≤ V ≤ 584, 57 ≤ L ≤ 58
Borderlands,
```

The `BuildAttribute.Verify()` method performs the actual matching logic against the package's `Summary.Version` and `Summary.LicenseeVersion`.

### Build Properties

Once a build is detected, three key properties are configured:

| Property | Type | Purpose |
|----------|------|---------|
| `Build.Name` | `BuildName` | Identifies specific game/engine variant |
| `Build.Generation` | `BuildGeneration` | Groups builds by engine family (UE1, UE2, UE3, UE4, etc.) |
| `Build.Flags` | `BuildFlags` | Indicates platform (Console, Xenon) and cooking state |

Sources: [src/UnrealPackage.cs:108-277](), [src/UnrealPackage.cs:177-1027]()

---

## EngineBranch Configuration

After build detection, an `EngineBranch` instance is created to encapsulate version-specific behavior. The branch system provides two primary customization mechanisms:

```mermaid
graph TB
    subgraph "EngineBranch Hierarchy"
        Base["DefaultEngineBranch"]
        Willow["EngineBranchWillow<br/>(Borderlands)"]
        RSS["EngineBranchRSS<br/>(Batman Arkham)"]
        SFX["EngineBranchSFX<br/>(Mass Effect)"]
        Other["Other Specialized Branches"]
        
        Base --> Willow
        Base --> RSS
        Base --> SFX
        Base --> Other
    end
    
    subgraph "Flag Mapping System"
        ObjectFlags["ObjectFlagsMap<br/>ObjectFlag → bit position"]
        PropertyFlags["PropertyFlagsMap<br/>PropertyFlag → bit position"]
        FunctionFlags["FunctionFlagsMap<br/>FunctionFlag → bit position"]
        ClassFlags["ClassFlagsMap<br/>ClassFlag → bit position"]
    end
    
    subgraph "Token Factory System"
        TokenMap["TokenMap<br/>opcode byte → Token type"]
        CustomTokens["CustomTokens<br/>Game-specific opcodes"]
        NativeTable["NativeTable<br/>Native function registry"]
    end
    
    Base --> ObjectFlags
    Base --> PropertyFlags
    Base --> FunctionFlags
    Base --> ClassFlags
    
    Base --> TokenMap
    Willow --> CustomTokens
    RSS --> CustomTokens
    
    style Base fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TokenMap fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**EngineBranch Configuration Architecture**

### Flag Mapping

The `EnumFlagsMap` dictionary maps flag enum types to their version-specific bit positions. For example, `ObjectFlag.Public` may be bit 0 in UE1 but bit 2 in UE3. The `UnrealFlags<T>` wrapper uses these maps to provide version-agnostic flag checking:

```
PropertyFlags.HasFlag(PropertyFlag.Net)  // Uses map to check correct bit
```

### Token Factory

The token factory maps bytecode opcodes (0x00-0xFF) to `Token` class constructors. Different builds may assign different meanings to the same opcode, so each branch configures its own mapping.

For detailed information on flag handling, see [UnrealFlags System](#5.3). For token decompilation, see [Bytecode Token System](#4.4).

Sources: [src/UnrealPackage.cs:108-277](), [src/Branch/EngineBranch.cs]()

---

## Stream System

The stream layer provides a buffered, version-aware interface for reading binary data from package files. It consists of two primary classes:

```mermaid
graph TB
    FileStream["FileStream<br/>(System.IO)"]
    
    UPackageStream["UPackageStream<br/>Package-level stream"]
    UR["UnrealReader UR<br/>Deserialization methods"]
    UW["UnrealWriter UW<br/>Serialization methods"]
    
    UObjectStream["UObjectStream<br/>Object-level stream"]
    Buffer["byte[] Buffer<br/>Object data"]
    
    FileStream --> UPackageStream
    UPackageStream --> UR
    UPackageStream --> UW
    
    UPackageStream --> UObjectStream
    Buffer --> UObjectStream
    
    style UPackageStream fill:#f9f9f9,stroke:#333,stroke-width:3px
    style UR fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Stream Layer Architecture**

### UPackageStream

`UPackageStream` wraps the underlying file stream and maintains package-level state:

| Member | Type | Purpose |
|--------|------|---------|
| `Package` | `UnrealPackage` | Back-reference to owning package |
| `Version` | `uint` | Package version (from Summary) |
| `LicenseeVersion` | `uint` | Licensee version (from Summary) |
| `UR` | `UnrealReader` | Binary reader with version-aware methods |
| `Decoder` | `IBufferDecoder?` | Optional decryption/decompression |

### UnrealReader

`UnrealReader` extends `BinaryReader` with Unreal-specific deserialization methods:

- `ReadIndex()`: Deserializes compact index (1-5 bytes) or int32 based on version
- `ReadString()`: Deserializes length-prefixed ANSI or Unicode string
- `ReadName()`: Deserializes `UName` (index + number) with version-specific logic
- `ReadCompactIndex()`: Variable-length signed integer (0x40, 0x80 continuation bits)

All read methods automatically respect endianness and version-specific encoding changes.

Sources: [src/UnrealStream.cs:256-596](), [src/UnrealStream.cs:18-81]()

---

## Table Deserialization

Package tables are read sequentially after header deserialization. Each table is located via offsets and counts stored in `PackageFileSummary`:

```mermaid
graph TB
    Summary["PackageFileSummary"]
    
    subgraph "Name Table"
        NameOffset["NameOffset: int"]
        NameCount["NameCount: int"]
        NameItems["UNameTableItem[]<br/>String pool entries"]
    end
    
    subgraph "Import Table"
        ImportOffset["ImportOffset: int"]
        ImportCount["ImportCount: int"]
        ImportItems["UImportTableItem[]<br/>External references"]
    end
    
    subgraph "Export Table"
        ExportOffset["ExportOffset: int"]
        ExportCount["ExportCount: int"]
        ExportItems["UExportTableItem[]<br/>Package-defined objects"]
    end
    
    Summary --> NameOffset
    Summary --> NameCount
    NameOffset --> NameItems
    NameCount --> NameItems
    
    Summary --> ImportOffset
    Summary --> ImportCount
    ImportOffset --> ImportItems
    ImportCount --> ImportItems
    
    Summary --> ExportOffset
    Summary --> ExportCount
    ExportOffset --> ExportItems
    ExportCount --> ExportItems
    
    style NameItems fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ImportItems fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ExportItems fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Table Structure and Location**

### Name Table

The name table is a string pool that all other structures reference by index:

```
Stream.Seek(Summary.NameOffset, SeekOrigin.Begin);
for (int i = 0; i < Summary.NameCount; i++) {
    var nameItem = new UNameTableItem();
    nameItem.Deserialize(Stream);
    Names.Add(nameItem);
}
```

Each `UNameTableItem` contains:
- `Name`: The string value (ANSI or Unicode)
- `Flags`: Name flags (unused in most versions)

### Import Table

The import table describes external object references (from other packages):

Each `UImportTableItem` contains:
- `ClassPackage`: UName reference to package containing the class
- `ClassName`: UName reference to the class name
- `OuterIndex`: Index to outer object (may reference another import)
- `ObjectName`: UName reference to the object's name

### Export Table

The export table describes objects defined within this package:

Each `UExportTableItem` contains critical metadata for object construction:

| Field | Type | Purpose |
|-------|------|---------|
| `ClassIndex` | `int` | Index to class definition (import or export) |
| `SuperIndex` | `int` | Index to super class (if applicable) |
| `OuterIndex` | `int` | Index to outer/container object |
| `ObjectName` | `UName` | Name of the object |
| `ObjectFlags` | `ulong` | Object flags (RF_Public, RF_Transient, etc.) |
| `SerialSize` | `int` | Size of object data in bytes |
| `SerialOffset` | `int` | Absolute file offset to object data |

For detailed export table structure, see [UExportTableItem.Deserialize()]().

Sources: [src/UnrealPackage.cs:108-277](), [src/Core/Tables/UExportTableItem.cs:338-478]()

---

## Object Construction

After tables are loaded, `UnrealPackage.InitializePackage()` constructs `UObject` instances for all exports. This phase creates the object hierarchy without loading any object data:

```mermaid
flowchart TD
    Init["InitializePackage()"]
    
    RegClasses["RegisterNativeClasses()<br/>Scan UnrealRegisterClassAttribute"]
    
    AllocArray["Allocate Objects array<br/>Size: ImportCount + ExportCount + 1"]
    
    ConstructImports["Construct fake import objects<br/>UObject with ImportTableItem"]
    
    LoopExports{"For each export"}
    
    ReadClass["Resolve ClassIndex → UClass<br/>May reference import or export"]
    
    Lookup["Lookup registered class<br/>By ClassName string"]
    
    Found{"Class registered?"}
    
    Instantiate["Instantiate registered class<br/>e.g. new UFunction()"]
    Default["Instantiate UnknownObject<br/>Generic wrapper"]
    
    SetMetadata["Set object metadata<br/>Name, Outer, Table, Flags"]
    
    StoreInArray["Store in Objects[exportIndex]"]
    
    Init --> RegClasses
    RegClasses --> AllocArray
    AllocArray --> ConstructImports
    ConstructImports --> LoopExports
    
    LoopExports --> ReadClass
    ReadClass --> Lookup
    Lookup --> Found
    
    Found -->|"Yes"| Instantiate
    Found -->|"No"| Default
    
    Instantiate --> SetMetadata
    Default --> SetMetadata
    
    SetMetadata --> StoreInArray
    StoreInArray --> LoopExports
    LoopExports -->|"Complete"| End["Object hierarchy ready"]
    
    style Init fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Lookup fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Object Construction Flow**

### Class Registration

Classes decorated with `[UnrealRegisterClass]` are automatically registered during the first call to `InitializePackage()`. The registration maps class names to types:

```
"Function" → typeof(UFunction)
"Class" → typeof(UClass)
"Property" → typeof(UProperty)
```

### Object Hierarchy

Objects are stored in a unified array where indices have semantic meaning:

| Index Range | Contents |
|-------------|----------|
| `0` | Null/None reference (always null) |
| `-ImportCount` to `-1` | Import objects (negative indices) |
| `1` to `ExportCount` | Export objects (positive indices) |

This scheme allows `UPackageIndex` to be a simple integer where the sign indicates import vs. export.

### Metadata Assignment

Each constructed object receives core metadata from its export table entry:

```
object.Package = this;
object.PackageIndex = new UPackageIndex(exportIndex);
object.Name = exportTable.ObjectName;
object.Outer = Objects[exportTable.OuterIndex];
object.Class = Objects[exportTable.ClassIndex] as UClass;
object.ObjectFlags = exportTable.ObjectFlags;
```

Sources: [src/UnrealPackage.cs:108-277]()

---

## Object Deserialization

Object deserialization is performed lazily via `UObject.Load()`, which reads and parses the object's data buffer:

```mermaid
flowchart TD
    Load["UObject.Load()"]
    
    CheckExport{"Is export?<br/>(index > 0)"}
    
    CheckSize{"SerialSize > 0?"}
    
    LoadBuffer["Load buffer from stream<br/>Seek to SerialOffset<br/>Read SerialSize bytes"]
    
    CreateStream["Create UObjectStream<br/>Wrap buffer"]
    
    CheckCDO{"Is ClassDefaultObject?"}
    
    DeserCDO["DeserializeClassDefault()<br/>Properties only"]
    DeserStd["Deserialize()<br/>Virtual dispatch"]
    
    DeserStruct["UStruct.Deserialize()<br/>Script, children, bytecode"]
    DeserClass["UClass.Deserialize()<br/>ClassFlags, components"]
    DeserFunc["UFunction.Deserialize()<br/>FunctionFlags, params"]
    DeserProp["UProperty.Deserialize()<br/>PropertyFlags, type info"]
    
    DeserProps["DeserializeProperties()<br/>Read tagged properties"]
    
    MarkDone["Set DeserializationState.Deserialized"]
    
    Load --> CheckExport
    CheckExport -->|"No"| Return["Return (imports not loadable)"]
    CheckExport -->|"Yes"| CheckSize
    CheckSize -->|"No"| MarkDone
    CheckSize -->|"Yes"| LoadBuffer
    
    LoadBuffer --> CreateStream
    CreateStream --> CheckCDO
    
    CheckCDO -->|"Yes"| DeserCDO
    CheckCDO -->|"No"| DeserStd
    
    DeserStd --> DeserStruct
    DeserStd --> DeserClass
    DeserStd --> DeserFunc
    DeserStd --> DeserProp
    
    DeserStruct --> DeserProps
    DeserClass --> DeserProps
    DeserFunc --> DeserProps
    DeserProp --> DeserProps
    
    DeserCDO --> DeserProps
    DeserProps --> MarkDone
    MarkDone --> Return
    
    style Load fill:#f9f9f9,stroke:#333,stroke-width:3px
    style DeserStd fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Object Deserialization Flow**

### Deserialization Phases

Each object type follows a hierarchical deserialization pattern:

1. **Base Deserialization** (`UObject.Deserialize()`):
   - `NetIndex` (if version < 322)
   - `StateFrame` (if HasStack flag)
   - Component template data (if applicable)

2. **Type-Specific Deserialization**:
   - `UField`: Reads `NextField` (linked list of fields)
   - `UStruct`: Reads `ScriptText`, `Children`, bytecode
   - `UClass`: Reads `ClassFlags`, components, interfaces
   - `UFunction`: Reads `NativeToken`, `FunctionFlags`
   - `UProperty`: Reads `ArrayDim`, `PropertyFlags`, `CategoryName`

3. **Property Deserialization** (`DeserializeProperties()`):
   - Reads tagged property list until `None` tag
   - Each property has name, type, size, and value
   - Properties are stored in `Properties` collection

### UObjectStream

The `UObjectStream` class provides a buffered view of the object's data:

```
public class UObjectStream : UPackageStream {
    protected byte[] Buffer;
    protected long ObjectOffset;  // Absolute offset in package
}
```

This allows objects to deserialize their data without affecting the main package stream position.

### Version-Specific Logic

Deserialization code is heavily guarded by version checks:

```
if (_Buffer.Version >= (uint)PackageObjectLegacyVersion.ArchetypeAddedToExports) {
    _ArchetypeIndex = stream.ReadInt32();
}
```

Conditional compilation directives further customize behavior for specific games:

```
#if BORDERLANDS2
if (Package.Build == UnrealPackage.GameBuild.BuildName.Borderlands2) {
    // Borderlands 2 specific logic
}
#endif
```

For details on property deserialization, see [Property Deserialization](#3.3). For bytecode deserialization, see [Bytecode Deserialization](#3.4).

Sources: [src/Core/Classes/UObject.cs:154-289](), [src/Core/Classes/UObject.cs:424-555](), [src/Core/Classes/UStruct.cs:76-278](), [src/Core/Classes/UClass.cs:145-669](), [src/Core/Classes/UFunction.cs:46-181](), [src/Core/Classes/Props/UProperty.cs:69-444]()

---

## Error Handling and State Management

The package loading system maintains state flags to track deserialization progress and handle errors gracefully:

```mermaid
graph TB
    subgraph "ObjectState Flags"
        Deserialized["Deserialized<br/>Load completed successfully"]
        Errorlized["Errorlized<br/>Exception during load"]
        Deserializing["Deserializing<br/>Load in progress"]
    end
    
    subgraph "Error Recovery"
        ThrownException["ThrownException<br/>Captured exception"]
        ExceptionPosition["ExceptionPosition<br/>Stream position at error"]
    end
    
    Load["UObject.Load()"]
    
    Load --> Deserializing
    Deserializing -->|"Success"| Deserialized
    Deserializing -->|"Failure"| Errorlized
    
    Errorlized --> ThrownException
    Errorlized --> ExceptionPosition
    
    style Load fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Object State Management**

### State Transitions

Object deserialization state follows a strict lifecycle:

1. **Uninitialized** (default): Object constructed but not loaded
2. **Deserializing**: `Load()` called, deserialization in progress
3. **Deserialized**: Successfully completed deserialization
4. **Errorlized**: Exception occurred during deserialization

The `Deserializing` flag prevents re-entrant deserialization attempts.

### Exception Handling

When deserialization fails, the system captures diagnostic information:

```csharp
catch (DeserializationException exception) {
    DeserializationState |= ObjectState.Errorlized;
    ThrownException = exception;
    ExceptionPosition = _Buffer.Position;
    LibServices.LogService.SilentException(exception);
}
```

This allows post-mortem analysis while preventing the exception from propagating and terminating the loading process.

### Partial Loading

Objects with errors remain accessible with whatever data was successfully loaded before the exception. This enables tools to display partially-loaded packages for debugging purposes.

Sources: [src/Core/Classes/UObject.cs:108-236]()

---

## Summary

The Package Loading System is a multi-layered architecture that transforms binary package files into navigable object hierarchies:

1. **Entry Point**: `UnrealLoader.LoadPackage()` provides the public API
2. **Stream Creation**: `UPackageStream` wraps the file stream with version-aware I/O
3. **Header Parsing**: `PackageFileSummary` metadata is deserialized
4. **Build Detection**: `GameBuild` system matches version numbers to game identity
5. **Branch Configuration**: `EngineBranch` configures flag maps and token factories
6. **Table Deserialization**: Name, Import, and Export tables are loaded
7. **Object Construction**: `UObject` instances are created from export entries
8. **Object Deserialization**: Individual objects load their data on-demand

The system's design prioritizes:
- **Version Flexibility**: Supports 100+ game builds across UE1-UE4
- **Lazy Loading**: Objects deserialize on-demand to minimize memory usage
- **Error Resilience**: Captures exceptions without terminating the load process
- **Extensibility**: New games can be supported by adding `BuildAttribute` and `EngineBranch` implementations

Sources: [src/UnrealPackage.cs](), [src/UnrealStream.cs](), [src/Core/Classes/UObject.cs](), [README.md]()

---

# Page: Object Model and Hierarchy

# Object Model and Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UDelegateProperty.cs](src/Core/Classes/Props/UDelegateProperty.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Classes/UStructDecompiler.cs](src/Core/Classes/UStructDecompiler.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Decompiler/IsCompilerAutoGeneratedHelper.cs](src/Decompiler/IsCompilerAutoGeneratedHelper.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealInterfaces.cs](src/UnrealInterfaces.cs)
- [src/UnrealMethods.cs](src/UnrealMethods.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This document describes the core object model and class hierarchy used throughout UELib to represent deserialized Unreal Engine package contents. It covers the fundamental base classes (`UObject`, `UField`, `UStruct`), their relationships, and how they form structured hierarchies within a package.

For information about package-level structures and tables, see [2.3](#2.3). For details on how objects are deserialized from binary data, see [3.2](#3.2). For decompilation of these objects to UnrealScript, see [4](#4).

---

## Overview

The Unreal Engine object model is a hierarchical system where all game assets, code, and data are represented as objects derived from a common base class. UELib faithfully reconstructs this hierarchy, providing classes that mirror Unreal Engine's internal type system.

The object model serves three primary purposes:
1. **Type System**: Defines the inheritance relationships between classes, structs, and properties
2. **Container Structure**: Organizes code elements (constants, enums, properties, functions) within their parent scopes
3. **Reference Graph**: Establishes relationships between objects through Class, Super, Outer, and Archetype references

---

## Core Object Model

### UObject: The Root Base Class

`UObject` is the root of all Unreal objects in UELib. Every deserialized export in a package is represented as a `UObject` or one of its derivatives.

**Key Responsibilities:**
- **Identity**: Stores `Name`, `ObjectFlags`, and `PackageIndex`
- **Hierarchy**: Maintains references to `Class`, `Outer`, and `Archetype`
- **Serialization**: Manages the `_Buffer` stream and deserialization state
- **Properties**: Contains default property values in the `Properties` collection

```mermaid
graph TB
    Package["UnrealPackage"]
    ExportTable["ExportTable<br/>(UExportTableItem[])"]
    ImportTable["ImportTable<br/>(UImportTableItem[])"]
    UObject["UObject<br/>(Base Class)"]
    
    Package -->|"Contains"| ExportTable
    Package -->|"Contains"| ImportTable
    
    ExportTable -->|"Describes"| UObject
    
    UObject -->|"PackageIndex"| ExportTable
    UObject -->|"Class (UPackageIndex)"| ExportTable
    UObject -->|"Class (UPackageIndex)"| ImportTable
    UObject -->|"Outer (UObject)"| UObject
    
    style UObject fill:#f9f9f9
    style Package fill:#f9f9f9
```

**Sources:** [src/Core/Classes/UObject.cs:16-658](), [src/Core/Tables/UExportTableItem.cs:10-330](), [src/UnrealPackage.cs:86-107]()

---

### Object Table Items and Indexing

Objects in a package are referenced through `UPackageIndex`, a type-safe wrapper around integer indices that can point to either exports (positive) or imports (negative).

| Index Value | Meaning | Table Reference |
|------------|---------|----------------|
| `> 0` | Export object (defined in this package) | `ExportTable[index - 1]` |
| `< 0` | Import object (external reference) | `ImportTable[-index - 1]` |
| `0` | None (null reference) | N/A |

```mermaid
graph LR
    UPackageIndex["UPackageIndex<br/>(int wrapper)"]
    
    UPackageIndex -->|"index > 0"| ExportTable["ExportTable<br/>UExportTableItem[]"]
    UPackageIndex -->|"index < 0"| ImportTable["ImportTable<br/>UImportTableItem[]"]
    
    ExportTable -->|"Describes"| ExportObject["Export UObject<br/>(Serialized in package)"]
    ImportTable -->|"Describes"| ImportRef["Import Reference<br/>(External object)"]
    
    ExportObject -->|"ClassIndex"| UPackageIndex
    ExportObject -->|"SuperIndex"| UPackageIndex
    ExportObject -->|"OuterIndex"| UPackageIndex
```

**Sources:** [src/UnrealPackage.cs:1-37](), [src/Core/Tables/UObjectTableItem.cs:1-60](), [src/Core/Tables/UExportTableItem.cs:15-120]()

---

## Field Hierarchy

### UField: Named Members

`UField` extends `UObject` to represent named members that can be organized into linked lists. This includes constants, enums, properties, functions, structs, and classes.

**Key Characteristics:**
- **Super Reference**: Points to the parent struct/class (for inheritance)
- **NextField Linking**: Forms a singly-linked list of sibling fields
- **Named Scope**: All fields have a `Name` and exist within a parent scope

```mermaid
graph TB
    UObject["UObject"]
    UField["UField"]
    UConst["UConst<br/>(Constant)"]
    UEnum["UEnum<br/>(Enumeration)"]
    UProperty["UProperty<br/>(Variable)"]
    UStruct["UStruct<br/>(Container)"]
    
    UObject -->|"extends"| UField
    UField -->|"extends"| UConst
    UField -->|"extends"| UEnum
    UField -->|"extends"| UProperty
    UField -->|"extends"| UStruct
    
    UField -->|"Super"| UStruct
    UField -->|"NextField"| UField
    
    style UField fill:#f9f9f9
```

**Sources:** [src/Core/Classes/UField.cs:1-80]()

### Field Linking Structure

Fields within a container (struct/class/state) are organized as a linked list through the `NextField` pointer. This allows sequential traversal of all members.

```mermaid
graph LR
    UStruct["UStruct<br/>(Container)"]
    Field1["UConst<br/>MAX_SIZE"]
    Field2["UEnum<br/>EType"]
    Field3["UProperty<br/>Health"]
    Field4["UFunction<br/>TakeDamage"]
    
    UStruct -->|"Children"| Field1
    Field1 -->|"NextField"| Field2
    Field2 -->|"NextField"| Field3
    Field3 -->|"NextField"| Field4
    Field4 -->|"NextField"| Null["null"]
```

The `EnumerateFields<T>()` extension method provides convenient iteration:
- Traverses the `NextField` chain starting from `Children`
- Filters by type `T` (e.g., `UProperty`, `UFunction`)
- Used extensively for reflection and decompilation

**Sources:** [src/Core/Classes/UField.cs:1-80](), [src/Core/Classes/UStruct.cs:33-56]()

---

## Struct and Class Hierarchy

### UStruct: The Container Base

`UStruct` is the fundamental container type that can hold child fields (constants, enums, properties, functions) and executable bytecode. It forms the basis for `UClass`, `UFunction`, and `UState`.

**Serialized Members:**
- **Children**: First field in the linked list (`UField`)
- **ScriptText/CppText**: Editor-only source code references (`UTextBuffer`)
- **ScriptOffset/ScriptSize**: Location of bytecode in the package
- **ByteCodeManager**: Manages deserialization and decompilation of bytecode
- **StructFlags**: Attributes like `Native`, `Transient`, `Immutable`

```mermaid
graph TB
    UField["UField"]
    UStruct["UStruct<br/>(Container + Bytecode)"]
    UFunction["UFunction<br/>(Callable Method)"]
    UState["UState<br/>(Behavior State)"]
    UClass["UClass<br/>(Type Definition)"]
    UScriptStruct["UScriptStruct<br/>(Data-only Struct)"]
    
    UField -->|"extends"| UStruct
    UStruct -->|"extends"| UFunction
    UStruct -->|"extends"| UState
    UStruct -->|"extends"| UClass
    UStruct -->|"extends"| UScriptStruct
    
    UStruct -->|"Children"| UField
    UStruct -->|"ByteCodeManager"| ByteCode["UByteCodeDecompiler"]
    
    style UStruct fill:#f9f9f9
```

**Sources:** [src/Core/Classes/UStruct.cs:12-75]()

---

### UClass: Type Definitions

`UClass` represents an Unreal class definition, extending `UState` with class-specific metadata such as configuration, components, and interface implementations.

**Unique Members:**
- **ClassFlags**: Attributes like `Abstract`, `Placeable`, `NativeReplication`
- **Within**: The class within which this class can be instantiated
- **ConfigName**: Configuration file category (e.g., "Engine", "Game")
- **ComponentDefaultObjectMap**: Default component instances
- **ImplementedInterfaces**: Interfaces this class implements
- **ClassDependencies/PackageImportNames**: Legacy dependency tracking (deprecated in UE3)

```mermaid
graph TB
    UClass["UClass<br/>MyWeapon"]
    Super["UClass<br/>Weapon"]
    Within["UClass<br/>Pawn"]
    
    Const1["UConst<br/>MAX_AMMO"]
    Enum1["UEnum<br/>EFireMode"]
    Prop1["UProperty<br/>AmmoCount"]
    Prop2["UProperty<br/>bIsLoaded"]
    Func1["UFunction<br/>Fire"]
    Func2["UFunction<br/>Reload"]
    
    UClass -->|"Super"| Super
    UClass -->|"Within"| Within
    UClass -->|"Children"| Const1
    
    Const1 -->|"NextField"| Enum1
    Enum1 -->|"NextField"| Prop1
    Prop1 -->|"NextField"| Prop2
    Prop2 -->|"NextField"| Func1
    Func1 -->|"NextField"| Func2
    
    style UClass fill:#f9f9f9
```

**Sources:** [src/Core/Classes/UClass.cs:9-145]()

---

### UFunction: Callable Methods

`UFunction` represents a function or operator, with metadata describing parameters, return values, and execution flags.

**Key Members:**
- **FunctionFlags**: Attributes like `Native`, `Final`, `Operator`, `Delegate`, `NetReliable`
- **NativeToken**: Index into the native function table for native functions
- **OperPrecedence**: Operator precedence for operator functions
- **RepOffset**: Replication offset for replicated functions
- **FriendlyName**: Human-readable name (often same as `Name`)

**Parameter Representation:**  
Function parameters are represented as `UProperty` objects with the `Parm` flag set. The return value has the `ReturnParm` flag.

```mermaid
graph LR
    UFunction["UFunction<br/>TakeDamage"]
    
    Param1["UProperty<br/>DamageAmount<br/>(Parm)"]
    Param2["UProperty<br/>DamageType<br/>(Parm, OptionalParm)"]
    Param3["UProperty<br/>Instigator<br/>(Parm)"]
    Return["UProperty<br/>ReturnValue<br/>(Parm, ReturnParm)"]
    Local1["UProperty<br/>ActualDamage"]
    
    UFunction -->|"Children"| Param1
    Param1 -->|"NextField"| Param2
    Param2 -->|"NextField"| Param3
    Param3 -->|"NextField"| Return
    Return -->|"NextField"| Local1
```

**Sources:** [src/Core/Classes/UFunction.cs:9-238]()

---

### UState: Behavior States

`UState` represents a state in Unreal's state machine system, inheriting from `UStruct` to contain functions and properties specific to that state.

**Unique Members:**
- **ProbeMask**: Bitmask of functions being probed by this state
- **IgnoreMask**: Bitmask of functions being ignored in this state (deprecated in UE3)
- **LabelTableOffset**: Offset to state labels in bytecode
- **StateFlags**: Attributes like `Auto`, `Simulated`
- **FuncMap**: Map of function names to implementations (UE3+)

States allow classes to have different behavior based on their current state, with functions overridden per-state.

**Sources:** [src/Core/Classes/UState.cs:14-144]()

---

## Property System

### UProperty: Variables and Parameters

`UProperty` is the base class for all variable and parameter declarations, storing type information, flags, and metadata.

**Core Attributes:**
- **Type**: The `PropertyType` enum value (e.g., `IntProperty`, `ObjectProperty`)
- **ArrayDim**: Array size (1 for non-arrays, >1 for static arrays)
- **PropertyFlags**: Extensive flag set including `EditConst`, `Config`, `Net`, `Parm`, `ReturnParm`
- **CategoryName**: Editor category for grouping properties
- **ArrayEnum**: Enum used for array indexing (if applicable)
- **RepOffset**: Replication offset for replicated properties

### Property Type Hierarchy

UELib provides specialized `UProperty` subclasses for each property type:

```mermaid
graph TB
    UField["UField"]
    UProperty["UProperty<br/>(Base)"]
    
    ByteProp["UByteProperty<br/>(byte/enum)"]
    IntProp["UIntProperty"]
    FloatProp["UFloatProperty"]
    BoolProp["UBoolProperty"]
    StrProp["UStrProperty"]
    NameProp["UNameProperty"]
    
    ObjectProp["UObjectProperty<br/>(object references)"]
    ClassProp["UClassProperty"]
    InterfaceProp["UInterfaceProperty"]
    ComponentProp["UComponentProperty"]
    
    ArrayProp["UArrayProperty<br/>(dynamic arrays)"]
    StructProp["UStructProperty<br/>(struct values)"]
    DelegateProp["UDelegateProperty<br/>(function refs)"]
    MapProp["UMapProperty<br/>(UE3+)"]
    
    UField -->|"extends"| UProperty
    UProperty -->|"extends"| ByteProp
    UProperty -->|"extends"| IntProp
    UProperty -->|"extends"| FloatProp
    UProperty -->|"extends"| BoolProp
    UProperty -->|"extends"| StrProp
    UProperty -->|"extends"| NameProp
    
    UProperty -->|"extends"| ObjectProp
    ObjectProp -->|"extends"| ClassProp
    ObjectProp -->|"extends"| InterfaceProp
    ObjectProp -->|"extends"| ComponentProp
    
    UProperty -->|"extends"| ArrayProp
    UProperty -->|"extends"| StructProp
    UProperty -->|"extends"| DelegateProp
    UProperty -->|"extends"| MapProp
    
    style UProperty fill:#f9f9f9
```

**Key Property Types:**

| Class | Purpose | Inner Reference |
|-------|---------|-----------------|
| `UByteProperty` | 8-bit integers or enum values | `Enum` field points to `UEnum` |
| `UObjectProperty` | Object references | `PropertyClass` specifies allowed type |
| `UClassProperty` | Class references (meta-objects) | Extends `UObjectProperty` |
| `UArrayProperty` | Dynamic arrays (TArray) | `InnerProperty` specifies element type |
| `UStructProperty` | Struct instances | `Struct` field points to `UScriptStruct` |
| `UDelegateProperty` | Delegate references | `Function` and `Delegate` specify signature |

**Sources:** [src/Core/Classes/Props/UProperty.cs:10-67](), [src/Core/Classes/Props/UDelegateProperty.cs:1-64]()

---

## Object Relationships

### The Four Key References

Every `UObject` participates in a web of relationships that define its role and location in the package hierarchy:

```mermaid
graph TB
    MyObject["UObject<br/>MyPawnInstance"]
    Class["UClass<br/>MyPawn"]
    Super["UClass<br/>Pawn"]
    Outer["UObject<br/>MyLevel"]
    Archetype["UObject<br/>Default__MyPawn"]
    
    MyObject -->|"Class<br/>(what am I?)"| Class
    Class -->|"Super<br/>(what do I inherit?)"| Super
    MyObject -->|"Outer<br/>(who owns me?)"| Outer
    MyObject -->|"Archetype<br/>(what are my defaults?)"| Archetype
    
    style MyObject fill:#f9f9f9
```

### Reference Descriptions

**Class (UClass)**  
Defines the type of the object. Points to the `UClass` that describes this object's structure, functions, and properties. Null only for `UClass` objects themselves (since they are meta-objects).

**Super (UStruct)**  
Points to the parent struct/class in the inheritance hierarchy. Used by `UField` derivatives to enable inheritance of members. Traversed via `EnumerateSuper()`.

**Outer (UObject)**  
Defines the ownership and scoping relationship. The outer is the "container" of an object:
- For a `UFunction`, the outer is its containing `UClass`
- For a `UProperty` in a function, the outer is the `UFunction`
- For a subobject, the outer is the owning object

The outer chain defines the full path of an object (e.g., `Engine.Actor.TakeDamage`).

**Archetype (UObject)** *(UE3+ only)*  
Points to the template object from which default values are inherited. Typically points to a `ClassDefaultObject` (an object with the `ClassDefaultObject` flag). Used for property value inheritance in the Unreal editor.

**Sources:** [src/Core/Classes/UObject.cs:58-76](), [src/Core/Tables/UExportTableItem.cs:15-58]()

---

## Object Lifecycle and Identity

### Deserialization Flow

```mermaid
graph TD
    Start["Package Loaded"]
    
    CreateObj["UObject Constructed<br/>(from export table)"]
    LoadObj["Load() Called"]
    
    CheckStream{Has<br/>SerialSize > 0?}
    CreateStream["LoadStream()<br/>Create UObjectStream"]
    Deserialize["Deserialize()<br/>Read object data"]
    
    CheckProps{Has<br/>Properties?}
    DeserProps["DeserializeProperties()<br/>Read default values"]
    Complete["Deserialization Complete"]
    
    Start --> CreateObj
    CreateObj --> LoadObj
    LoadObj --> CheckStream
    
    CheckStream -->|Yes| CreateStream
    CheckStream -->|No| Complete
    
    CreateStream --> Deserialize
    Deserialize --> CheckProps
    
    CheckProps -->|Yes| DeserProps
    CheckProps -->|No| Complete
    DeserProps --> Complete
```

### Object Flags and Identity

Objects carry a 64-bit `ObjectFlags` field that describes their characteristics and role:

| Flag Category | Example Flags | Purpose |
|---------------|--------------|---------|
| **Access** | `Public`, `Protected`, `Private` | Visibility control |
| **Lifecycle** | `Transient`, `Native`, `ClassDefaultObject` | Persistence and generation |
| **Behavior** | `HasStack`, `Standalone`, `PerObjectConfig` | Runtime characteristics |
| **Editor** | `Placeable`, `EditInlineNew` | Editor integration |

The `ClassDefaultObject` flag is particularly important—it marks template objects that hold default property values for a class. These objects follow the naming pattern `Default__ClassName`.

**Sources:** [src/Core/Classes/UObject.cs:108-576](), [src/Flags/ObjectFlag.cs:1-100]()

---

## Summary: Class Roles

| Class | Purpose | Key Features | Example |
|-------|---------|--------------|---------|
| `UObject` | Root base class | Identity, serialization, properties | All objects |
| `UField` | Named member | Linked lists, inheritance | Base for all members |
| `UStruct` | Container + bytecode | Children fields, script | Base for executable types |
| `UClass` | Type definition | Class flags, components, interfaces | `Actor`, `Pawn` |
| `UFunction` | Callable method | Parameters, flags, bytecode | `TakeDamage()` |
| `UState` | Behavior state | State flags, function map | `Attacking`, `Idle` |
| `UProperty` | Variable/parameter | Type info, flags, metadata | `Health`, `Ammo` |
| `UConst` | Constant | Name and value | `MAX_HEALTH` |
| `UEnum` | Enumeration | Named values | `ETeam`, `EDamageType` |

**Sources:** [README.md:9-21](), [src/Core/Classes/UObject.cs:16-22](), [src/Core/Classes/UField.cs:1-10](), [src/Core/Classes/UStruct.cs:12-18](), [src/Core/Classes/UClass.cs:9-13](), [src/Core/Classes/UFunction.cs:9-13](), [src/Core/Classes/UState.cs:14-18](), [src/Core/Classes/Props/UProperty.cs:10-14]()

---

# Page: Table Structures

# Table Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/UEnumDecompiler.cs](src/Core/Classes/UEnumDecompiler.cs)
- [src/Core/Classes/UMetaData.cs](src/Core/Classes/UMetaData.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UTextBufferDecompiler.cs](src/Core/Classes/UTextBufferDecompiler.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Core/Tables/UImportTableItem.cs](src/Core/Tables/UImportTableItem.cs)
- [src/Core/Tables/UNameTableItem.cs](src/Core/Tables/UNameTableItem.cs)
- [src/Core/Tables/UObjectTableItem.cs](src/Core/Tables/UObjectTableItem.cs)
- [src/Core/Tables/UTableItem.cs](src/Core/Tables/UTableItem.cs)
- [src/Core/Types/UArray.cs](src/Core/Types/UArray.cs)
- [src/Core/Types/UName.cs](src/Core/Types/UName.cs)
- [src/Engine/Classes/UFont.cs](src/Engine/Classes/UFont.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This page documents the three fundamental table structures that form the core index system of Unreal packages: the Name Table, Import Table, and Export Table. These tables provide the indirection layer that allows objects to reference each other by index rather than by direct pointer, enabling efficient serialization and lazy loading.

For information about how objects are loaded and deserialized from these tables, see [Object Deserialization](#3.2). For details on how the package loading system initializes these tables, see [Package Loading System](#2.1). For the object model that these tables describe, see [Object Model and Hierarchy](#2.2).

## Table System Overview

The Unreal package format organizes all metadata into three parallel arrays that work together to describe the complete object graph:

| Table | Purpose | Item Type | Key Fields |
|-------|---------|-----------|------------|
| Name Table | String pool for all identifiers | `UNameTableItem` | Name, Flags |
| Import Table | External object references | `UImportTableItem` | ClassPackageName, ClassName, ObjectName, OuterIndex |
| Export Table | Package-defined objects | `UExportTableItem` | ClassIndex, SuperIndex, ObjectName, OuterIndex, SerialOffset, SerialSize |

All three tables inherit from the abstract base `UTableItem` [src/Core/Tables/UTableItem.cs:8-30]() which provides the foundational `Index`, `Offset`, and `Size` properties.

### Table Indexing System

```mermaid
graph TB
    subgraph "Index Space"
        Zero["Index 0<br/>(Special: None)"]
        PositiveIndices["Positive Indices<br/>1, 2, 3, ...<br/>Export Table"]
        NegativeIndices["Negative Indices<br/>-1, -2, -3, ...<br/>Import Table"]
    end
    
    subgraph "Export Table"
        Export1["ExportTableItem[0]<br/>Index = 0<br/>UPackageIndex = 1"]
        Export2["ExportTableItem[1]<br/>Index = 1<br/>UPackageIndex = 2"]
        Export3["ExportTableItem[2]<br/>Index = 2<br/>UPackageIndex = 3"]
    end
    
    subgraph "Import Table"
        Import1["ImportTableItem[0]<br/>Index = 0<br/>UPackageIndex = -1"]
        Import2["ImportTableItem[1]<br/>Index = 1<br/>UPackageIndex = -2"]
        Import3["ImportTableItem[2]<br/>Index = 2<br/>UPackageIndex = -3"]
    end
    
    Zero -.-> None["null/None"]
    PositiveIndices --> Export1
    PositiveIndices --> Export2
    PositiveIndices --> Export3
    NegativeIndices --> Import1
    NegativeIndices --> Import2
    NegativeIndices --> Import3
    
    Export1 --> UObject1["UObject<br/>PackageIndex = 1"]
    Export2 --> UObject2["UObject<br/>PackageIndex = 2"]
    Import1 -.->|"External Reference"| CorePackage["Core.Object"]
```

**Diagram: Package Index Space**

The index system uses zero as a sentinel for `None`, positive integers for exports (adding 1 to the array index), and negative integers for imports (negating the array index + 1).

Sources: [src/Core/Tables/UExportTableItem.cs:522-525](), [src/Core/Tables/UImportTableItem.cs:91-94]()

## Name Table (`UNameTableItem`)

The Name Table is a string pool containing all unique identifiers used throughout the package. Every object name, class name, property name, and function name is stored here exactly once and referenced by index.

### Structure

```mermaid
classDiagram
    class UTableItem {
        <<abstract>>
        +int Index
        +int Offset
        +int Size
    }
    
    class UNameTableItem {
        +string Name
        +ulong Flags
        +ushort NonCasePreservingHash
        +ushort CasePreservingHash
        +Serialize(stream)
        +Deserialize(stream)
    }
    
    class UName {
        -UNameTableItem _NameItem
        -int _Number
        +string Name
        +int Number
        +int Index
        +string Text
        +IsNone() bool
    }
    
    UTableItem <|-- UNameTableItem
    UName o-- UNameTableItem : references
```

**Diagram: Name Table Class Structure**

The `UNameTableItem` [src/Core/Tables/UNameTableItem.cs:10-133]() stores the actual string data, while `UName` [src/Core/Types/UName.cs:8-118]() provides a reference type that combines a name table index with an optional numeric suffix.

Sources: [src/Core/Tables/UNameTableItem.cs:10-133](), [src/Core/Types/UName.cs:8-118]()

### UName: Name References with Numbers

The `UName` type represents a name reference that can optionally include a numeric suffix for disambiguation. For example, multiple properties named `Component` in the same scope would be stored as `Component_0`, `Component_1`, etc.

| Field | Type | Purpose |
|-------|------|---------|
| `_NameItem` | `UNameTableItem` | Reference to the name table entry |
| `_Number` | `int` | Numeric suffix (0 = no suffix) |
| `Text` | `string` | Computed display name (e.g., "Component_1") |

```mermaid
graph LR
    subgraph "Name Table"
        N0["[0] 'None'"]
        N1["[1] 'Core'"]
        N2["[2] 'Object'"]
        N3["[3] 'Component'"]
    end
    
    subgraph "UName References"
        U1["UName<br/>Index=3, Number=0<br/>Text='Component'"]
        U2["UName<br/>Index=3, Number=1<br/>Text='Component_1'"]
        U3["UName<br/>Index=3, Number=2<br/>Text='Component_2'"]
    end
    
    U1 --> N3
    U2 --> N3
    U3 --> N3
```

**Diagram: UName Number Suffix System**

Sources: [src/Core/Types/UName.cs:15-24]()

### Serialization Format

The name table serialization varies by package version:

**Pre-UE3 (Version < 64):**
- ANSI null-terminated string [src/Core/Tables/UNameTableItem.cs:66-68]()
- 32-bit flags (if version < 195) or 64-bit flags (if version >= 195) [src/Core/Tables/UNameTableItem.cs:70-77]()

**UE3+ (Version >= 64):**
- Length-prefixed string (compact integer + characters + null terminator) [src/Core/Tables/UNameTableItem.cs:61-64]()
- 64-bit flags [src/Core/Tables/UNameTableItem.cs:70-72]()

**UE4:**
- Specialized serialization via `PackageSerializerUE4` [src/Core/Tables/UNameTableItem.cs:53]()
- Includes case-preserving and non-case-preserving hash values [src/Core/Tables/UNameTableItem.cs:36-39]()

Sources: [src/Core/Tables/UNameTableItem.cs:56-116](), [src/UnrealStream.cs:369-383]()

## Import Table (`UImportTableItem`)

The Import Table describes objects defined in other packages that are referenced by this package. Each import specifies the external object's fully qualified name and class.

### Structure

```mermaid
classDiagram
    class UObjectTableItem {
        <<abstract>>
        +UnrealPackage Owner
        +UObject Object
        +UName ObjectName
        +UPackageIndex OuterIndex
        +UName ObjectPackageName
        +GetPath() string
        +GetReferencePath() string
    }
    
    class UImportTableItem {
        +UName ClassPackageName
        +UName ClassName
        +Serialize(stream)
        +Deserialize(stream)
        +GetReferencePath() string
    }
    
    UObjectTableItem <|-- UImportTableItem
```

**Diagram: Import Table Class Structure**

Sources: [src/Core/Tables/UImportTableItem.cs:10-96](), [src/Core/Tables/UObjectTableItem.cs:14-157]()

### Import Table Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `ClassPackageName` | `UName` | Package containing the class definition | "Core" |
| `ClassName` | `UName` | Name of the class (without "U" prefix) | "Object" |
| `OuterIndex` | `UPackageIndex` | Index to the outer object (can be another import or 0) | 0 (package level) |
| `ObjectName` | `UName` | Name of the imported object | "Vector" |

An import with `ClassPackageName="Core"`, `ClassName="Class"`, `ObjectName="Object"` represents a reference to the class `Core.Object`.

### Import Resolution Example

```mermaid
graph TB
    subgraph "Import Table Entries"
        I1["Import[-1]<br/>ClassPackage: Core<br/>Class: Package<br/>Outer: 0<br/>Name: Engine"]
        I2["Import[-2]<br/>ClassPackage: Core<br/>Class: Class<br/>Outer: -1<br/>Name: Actor"]
        I3["Import[-3]<br/>ClassPackage: Engine<br/>Class: Actor<br/>Outer: 0<br/>Name: MyActor"]
    end
    
    subgraph "Resolved References"
        R1["Package: Core.Engine"]
        R2["Class: Engine.Actor"]
        R3["Object: MyActor"]
    end
    
    I1 --> R1
    I2 --> R2
    I3 --> R3
    I2 -.->|"Outer"| I1
```

**Diagram: Import Outer Chain**

The `OuterIndex` field creates a hierarchical structure where imports can reference other imports as their outer, building the complete object path.

Sources: [src/Core/Tables/UImportTableItem.cs:17-39](), [src/Core/Tables/UImportTableItem.cs:65-73]()

### Serialization Format

Import table entries are serialized in a fixed order [src/Core/Tables/UImportTableItem.cs:50-57]():

1. `ClassPackageName` (UName)
2. `ClassName` (UName)
3. `OuterIndex` (32-bit integer, always)
4. `ObjectName` (UName)

Sources: [src/Core/Tables/UImportTableItem.cs:50-73]()

## Export Table (`UExportTableItem`)

The Export Table describes all objects defined within this package. Each export provides the metadata necessary to deserialize the object's data from the package stream.

### Structure

```mermaid
classDiagram
    class UObjectTableItem {
        <<abstract>>
        +UName ObjectName
        +UPackageIndex OuterIndex
    }
    
    class UExportTableItem {
        +UPackageIndex ClassIndex
        +UPackageIndex SuperIndex
        +UPackageIndex ArchetypeIndex
        +ulong ObjectFlags
        +int SerialSize
        +int SerialOffset
        +uint ExportFlags
        +UMap~UName,UPackageIndex~ ComponentMap
        +UArray~int~ GenerationNetObjectCount
        +UGuid PackageGuid
        +uint PackageFlags
        +Serialize(stream)
        +Deserialize(stream)
    }
    
    UObjectTableItem <|-- UExportTableItem
```

**Diagram: Export Table Class Structure**

Sources: [src/Core/Tables/UExportTableItem.cs:15-588]()

### Export Table Fields

| Field | Type | Version | Description |
|-------|------|---------|-------------|
| `ClassIndex` | `UPackageIndex` | All | Index to the object's class (import or export) |
| `SuperIndex` | `UPackageIndex` | All | Index to the parent class (for UStruct objects) |
| `OuterIndex` | `int` | >= 50 | Index to the outer object (32-bit always) |
| `ObjectName` | `UName` | All | Name of the exported object |
| `ArchetypeIndex` | `UPackageIndex` | >= 220 | Index to the archetype/template object |
| `ObjectFlags` | `ulong` | All | Object behavior flags (32-bit before v195) |
| `SerialSize` | `int` | All | Size of object data in bytes |
| `SerialOffset` | `int` | All | Offset to object data in package |
| `ExportFlags` | `uint` | >= 247 | Export-specific flags |
| `ComponentMap` | `UMap<UName,UPackageIndex>` | 178-543 | Component name to index mapping (UE3) |
| `GenerationNetObjectCount` | `UArray<int>` | >= 322 | Net object counts per generation |
| `PackageGuid` | `UGuid` | >= 322 | GUID of source package |
| `PackageFlags` | `uint` | >= 475 | Flags of source package |

Sources: [src/Core/Tables/UExportTableItem.cs:17-107]()

### Object Flags Storage

Object flags underwent a significant expansion at version 195 (`ObjectFlagsSizeExpandedTo64Bits`). The storage format is complex due to endianness handling:

**Version < 195:**
- 32-bit unsigned integer [src/Core/Tables/UExportTableItem.cs:395-397]()

**Version >= 195:**
- 64-bit unsigned integer with byte-order swapping [src/Core/Tables/UExportTableItem.cs:382-392]()
- Big-endian: `(Flags << 32) | (Flags >> 32)`
- Little-endian: `(Flags >> 32) | (Flags << 32)`

This swapping ensures the low 32 bits contain the most commonly used flags regardless of endianness.

Sources: [src/Core/Tables/UExportTableItem.cs:362-397](), [src/Branch/PackageObjectLegacyVersion.cs:118]()

### Export to UObject Relationship

```mermaid
graph LR
    subgraph "Export Table"
        E1["ExportTableItem<br/>Index=0<br/>Name='MyClass'<br/>ClassIndex=-1<br/>SerialOffset=0x1000<br/>SerialSize=256"]
    end
    
    subgraph "Object Creation"
        Factory["UnrealPackage<br/>Creates UObject"]
    end
    
    subgraph "UObject Instance"
        O1["UObject<br/>Name='MyClass'<br/>Class=UClass<br/>ExportTable=E1<br/>_Buffer=Stream"]
    end
    
    E1 --> Factory
    Factory --> O1
    O1 -.->|"References"| E1
```

**Diagram: Export to Object Instantiation**

During package initialization, each export table entry is used to construct a corresponding `UObject` instance. The export's `SerialOffset` and `SerialSize` define where the object's binary data resides in the package file.

Sources: [src/Core/Classes/UObject.cs:44-48](), [src/Core/Classes/UObject.cs:290-327]()

### Serialization Format

The export serialization format is version-dependent with numerous game-specific variations [src/Core/Tables/UExportTableItem.cs:128-330](). The core structure (all versions):

1. `ClassIndex` (index)
2. `SuperIndex` (index)
3. `OuterIndex` (int32)
4. `ObjectName` (UName)
5. `ArchetypeIndex` (int32, if version >= 220)
6. `ObjectFlags` (uint32 or uint64)
7. `SerialSize` (index)
8. `SerialOffset` (index, if SerialSize > 0 or version >= 249)

Additional fields for UE3+ [src/Core/Tables/UExportTableItem.cs:259-329]():
- `ExportFlags` (if version >= 247)
- `GenerationNetObjectCount` array (if version >= 322)
- `PackageGuid` (if version >= 322)
- `PackageFlags` (if version >= 475)

Sources: [src/Core/Tables/UExportTableItem.cs:128-513]()

## UPackageIndex: The Universal Reference Type

`UPackageIndex` is the fundamental indirection mechanism used throughout the package format. It's a signed integer that references either an import (negative) or export (positive).

### Index Encoding

```mermaid
graph TD
    Index["UPackageIndex<br/>(signed int)"]
    
    Index -->|"== 0"| None["None/Null<br/>No reference"]
    Index -->|"> 0"| Export["Export Reference<br/>ExportTable[Index - 1]"]
    Index -->|"< 0"| Import["Import Reference<br/>ImportTable[(-Index) - 1]"]
    
    Export --> ExportObject["UObject<br/>(Package-defined)"]
    Import --> ImportObject["UObject<br/>(External reference)"]
```

**Diagram: UPackageIndex Resolution Logic**

| Package Index Value | Interpretation | Array Access |
|---------------------|----------------|--------------|
| 0 | None/null | - |
| 1 | Export 0 | `ExportTable[0]` |
| 2 | Export 1 | `ExportTable[1]` |
| -1 | Import 0 | `ImportTable[0]` |
| -2 | Import 1 | `ImportTable[1]` |

Sources: [src/Core/Classes/UObject.cs:42](), [src/Core/Tables/UExportTableItem.cs:522-525](), [src/Core/Tables/UImportTableItem.cs:91-94]()

### Usage Throughout the System

`UPackageIndex` is used pervasively to create the object graph:

**In UExportTableItem:**
- `ClassIndex` - references the class definition [src/Core/Tables/UExportTableItem.cs:19-25]()
- `SuperIndex` - references the parent class [src/Core/Tables/UExportTableItem.cs:27-35]()
- `OuterIndex` - references the outer object [src/Core/Tables/UObjectTableItem.cs:36-44]()
- `ArchetypeIndex` - references the archetype [src/Core/Tables/UExportTableItem.cs:48-58]()

**In UImportTableItem:**
- `OuterIndex` - references the outer object [src/Core/Tables/UObjectTableItem.cs:36-44]()

**In UObject:**
- `PackageIndex` - the object's own index [src/Core/Classes/UObject.cs:42]()
- Implicit conversions allow UObject to be used as UPackageIndex [src/Core/Classes/UObject.cs:809-817]()

Sources: [src/Core/Tables/UExportTableItem.cs:17-58](), [src/Core/Tables/UObjectTableItem.cs:36-44](), [src/Core/Classes/UObject.cs:42]()

## Table Loading Process

The three tables are loaded during package initialization in a specific order as part of the `PackageFileSummary` deserialization.

```mermaid
sequenceDiagram
    participant Loader as UnrealLoader
    participant Package as UnrealPackage
    participant Stream as UPackageStream
    participant Summary as PackageFileSummary
    
    Loader->>Package: LoadPackage(path)
    Package->>Stream: Open file
    Package->>Summary: Deserialize()
    
    Note over Summary: Read header metadata<br/>including table offsets
    
    Summary->>Stream: Seek(NameOffset)
    loop NameCount times
        Stream->>Summary: Deserialize UNameTableItem
    end
    Note over Package: Names table populated
    
    Summary->>Stream: Seek(ImportOffset)
    loop ImportCount times
        Stream->>Summary: Deserialize UImportTableItem
    end
    Note over Package: Imports table populated
    
    Summary->>Stream: Seek(ExportOffset)
    loop ExportCount times
        Stream->>Summary: Deserialize UExportTableItem
    end
    Note over Package: Exports table populated
    
    Package->>Package: InitializePackage()
    Note over Package: Create UObject instances<br/>for all exports
```

**Diagram: Table Loading Sequence**

The loading process follows these steps:

1. **Read Summary Header**: The `PackageFileSummary` at the file start contains table counts and offsets
2. **Load Name Table**: Stream seeks to `NameOffset` and reads `NameCount` entries
3. **Load Import Table**: Stream seeks to `ImportOffset` and reads `ImportCount` entries
4. **Load Export Table**: Stream seeks to `ExportOffset` and reads `ExportCount` entries
5. **Initialize Package**: Create `UObject` instances for each export (data not yet loaded)

Sources: [src/UnrealPackage.cs]() (implied from architecture)

### Table Memory Layout

```mermaid
graph TB
    subgraph "UnrealPackage"
        Names["List~UNameTableItem~ Names<br/>String pool"]
        Imports["List~UImportTableItem~ Imports<br/>External references"]
        Exports["List~UExportTableItem~ Exports<br/>Package objects"]
        Objects["List~UObject~ Objects<br/>Instantiated exports"]
    end
    
    subgraph "Table Item to Object Linking"
        E1["ExportTableItem[0]"]
        E2["ExportTableItem[1]"]
        O1["UObject[0]"]
        O2["UObject[1]"]
    end
    
    Exports --> E1
    Exports --> E2
    Objects --> O1
    Objects --> O2
    
    E1 -.->|"Table property"| O1
    E2 -.->|"Table property"| O2
    O1 -.->|"ExportTable property"| E1
    O2 -.->|"ExportTable property"| E2
```

**Diagram: Table Storage in UnrealPackage**

The `UnrealPackage` class maintains parallel lists: table items (metadata) and objects (deserialized instances). Each `UObject` maintains a reference back to its corresponding table entry via the `Table` property [src/Core/Classes/UObject.cs:44-48]().

Sources: [src/Core/Classes/UObject.cs:37-48]()

## Versioning Considerations

Table structures have evolved significantly across Unreal Engine versions. The serialization logic contains numerous version checks to handle this evolution.

### Major Version Milestones

| Version | Enum Constant | Change |
|---------|---------------|--------|
| 50 | - | OuterIndex added to exports |
| 64 | `Release64` | Length-prefixed strings in name table |
| 195 | `ObjectFlagsSizeExpandedTo64Bits` | Object flags expanded to 64-bit |
| 220 | `ArchetypeAddedToExports` | Archetype/template system added |
| 247 | `ExportFlagsAddedToExports` | Export-specific flags added |
| 322 | `NetObjectCountAdded` | Network replication metadata |
| 343 | `NumberAddedToName` | Name numbering system added |
| 543 | `ComponentMapDeprecated` | Component map removed |

Sources: [src/Branch/PackageObjectLegacyVersion.cs:1-360]()

### Game-Specific Variations

Many commercial games introduced custom modifications to the table format, controlled by preprocessor directives:

```mermaid
graph TD
    Standard["Standard UE3<br/>Serialization"]
    
    Standard --> BioShock["#if BIOSHOCK<br/>Extra integer fields"]
    Standard --> Batman["#if BATMAN<br/>Skip extra data"]
    Standard --> Huxley["#if HUXLEY<br/>Duplicate SerialSize"]
    Standard --> RocketLeague["#if ROCKETLEAGUE<br/>64-bit SerialOffset"]
    Standard --> Transformers["#if TRANSFORMERS<br/>Special flags"]
```

**Diagram: Game-Specific Table Variations**

These variations are resolved at compile time based on build configuration or at runtime based on `GameBuild` detection. The `EngineBranch` system (see [Engine Branches](#5.2)) provides the abstraction layer for handling these differences.

Sources: [src/Core/Tables/UExportTableItem.cs:133-315](), [src/Core/Tables/UNameTableItem.cs:99-106]()

### UE4 Divergence

Unreal Engine 4 introduced a significantly different table serialization format, handled by specialized serializers:

- `PackageSerializerUE4.Serialize(IUnrealStream, UNameTableItem)` [src/Core/Tables/UNameTableItem.cs:53]()
- `PackageSerializerUE4.Serialize(IUnrealStream, UExportTableItem)` [src/Core/Tables/UExportTableItem.cs:124]()
- `PackageSerializerUE4.Deserialize(IUnrealStream, UImportTableItem)` [src/Core/Tables/UImportTableItem.cs:62]()

These use a completely different binary layout and are documented separately in the UE4 branch implementation.

Sources: [src/Core/Tables/UNameTableItem.cs:53](), [src/Core/Tables/UExportTableItem.cs:124](), [src/Core/Tables/UImportTableItem.cs:62]()

---

# Page: Deserialization System

# Deserialization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BinaryMetaData.cs](src/BinaryMetaData.cs)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/UDefaultProperty.cs](src/Core/Classes/UDefaultProperty.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UObjectDecompiler.cs](src/Core/Classes/UObjectDecompiler.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Engine/Classes/UPrimitiveComponent.cs](src/Engine/Classes/UPrimitiveComponent.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)
- [src/UnrealTypes.cs](src/UnrealTypes.cs)

</details>



The Deserialization System is responsible for transforming binary package data from `.upk`, `.u`, and `.uasset` files into in-memory object structures that mirror Unreal Engine's internal representation. This system bridges the gap between raw byte streams and structured C# objects, handling version differences, platform-specific encodings, and game-specific variations across Unreal Engine 1 through early Unreal Engine 4.

This page provides an overview of the deserialization architecture and its major components. For detailed information about specific subsystems, see:
- Stream infrastructure and buffer management: [Stream System](#3.1)
- Object loading and initialization: [Object Deserialization](#3.2)
- Default property value parsing: [Property Deserialization](#3.3)
- Bytecode token parsing: [Bytecode Deserialization](#3.4)
- For package loading and initialization that precedes deserialization, see [Package Loading System](#2.1)
- For decompilation of deserialized objects, see [Decompilation System](#4)

---

## Deserialization Pipeline Overview

The deserialization process follows a three-phase pipeline that transforms binary data into typed object hierarchies:

```mermaid
flowchart TD
    Start["Binary Package File"] --> Phase1["Phase 1: Stream Initialization<br/>UPackageStream created<br/>Decoder configured"]
    Phase1 --> Phase2["Phase 2: Object Loading<br/>UObject.Load() called<br/>Buffer allocated"]
    Phase2 --> Phase3["Phase 3: Type-Specific Deserialization<br/>UObject.Deserialize()<br/>Properties/Bytecode parsed"]
    Phase3 --> End["In-Memory Object Graph"]
    
    Phase2 --> Buffer["UObjectStream<br/>(per-object buffer)"]
    Buffer --> Reader["UnrealReader<br/>(binary primitives)"]
    
    Phase3 --> PropPath["Property Path"]
    Phase3 --> BytecodePath["Bytecode Path"]
    
    PropPath --> DeserProps["DeserializeProperties()<br/>Tagged property format"]
    DeserProps --> PropLoop["For each UDefaultProperty:<br/>- Read tag header<br/>- Deserialize value<br/>- Type-specific logic"]
    
    BytecodePath --> DeserBytecode["DeserializeScript()<br/>Token stream format"]
    DeserBytecode --> TokenLoop["For each token:<br/>- Read opcode<br/>- Create token instance<br/>- Deserialize operands"]
    
    PropLoop --> PropertyCollection["DefaultPropertiesCollection"]
    TokenLoop --> ByteCodeList["List<ByteCode>"]
```

**Sources:** [src/Core/Classes/UObject.cs:154-237](), [src/UnrealStream.cs:686-842]()

---

## Core Components

The deserialization system is built around several interdependent components that each handle a specific aspect of binary data interpretation:

```mermaid
graph TB
    subgraph "Stream Layer"
        UPackageStream["UPackageStream<br/>File-level stream<br/>src/UnrealStream.cs:686"]
        UObjectStream["UObjectStream<br/>Per-object buffer<br/>src/UnrealStream.cs:885"]
        UnrealReader["UnrealReader<br/>Binary primitive reader<br/>src/UnrealStream.cs:256"]
    end
    
    subgraph "Object Layer"
        UObject["UObject<br/>Base deserialization<br/>src/Core/Classes/UObject.cs:21"]
        UExportTableItem["UExportTableItem<br/>Object metadata<br/>src/Core/Tables/UExportTableItem.cs:15"]
        ObjectBuffer["Buffer: UObjectStream<br/>src/Core/Classes/UObject.cs:82"]
    end
    
    subgraph "Property Layer"
        UDefaultProperty["UDefaultProperty<br/>Tagged property deserializer<br/>src/Core/Classes/UDefaultProperty.cs:18"]
        PropertyType["PropertyType enum<br/>Type discriminator<br/>src/UnrealTypes.cs:6"]
        DefaultPropertiesCollection["DefaultPropertiesCollection<br/>Property list<br/>src/Core/Classes/UObject.cs:96"]
    end
    
    subgraph "Version Layer"
        PackageObjectLegacyVersion["PackageObjectLegacyVersion<br/>Version milestones<br/>src/Branch/PackageObjectLegacyVersion.cs:5"]
        EngineBranch["EngineBranch<br/>Game-specific logic<br/>src/Branch/"]
        IUnrealArchive["IUnrealArchive<br/>Version accessor<br/>src/UnrealStream.cs:18"]
    end
    
    UPackageStream --> UnrealReader
    UObjectStream --> UnrealReader
    
    UExportTableItem --> UObject
    UObject --> ObjectBuffer
    ObjectBuffer --> UObjectStream
    
    UObject --> DefaultPropertiesCollection
    DefaultPropertiesCollection --> UDefaultProperty
    UDefaultProperty --> PropertyType
    
    UnrealReader --> IUnrealArchive
    IUnrealArchive --> PackageObjectLegacyVersion
    IUnrealArchive --> EngineBranch
    
    UObject -.version checks.-> PackageObjectLegacyVersion
    UDefaultProperty -.version checks.-> PackageObjectLegacyVersion
```

**Sources:** [src/UnrealStream.cs:18-81](), [src/Core/Classes/UObject.cs:21-273](), [src/Core/Classes/UDefaultProperty.cs:18-238](), [src/Branch/PackageObjectLegacyVersion.cs:5-362]()

---

## Stream Infrastructure

The stream infrastructure provides the foundation for all binary reading operations. It implements a hierarchical stream model where package-level streams spawn per-object streams that share version and configuration context:

### Stream Hierarchy

| Stream Type | Purpose | Lifespan | Key Methods |
|------------|---------|----------|-------------|
| `UPackageStream` | Package file I/O, manages decoder | Entire package lifetime | `ReadName()`, `ReadObject<T>()`, `PostInit()` |
| `UObjectStream` | Per-object buffer wrapper | Single object load operation | `Read()`, `Seek()`, `Position` |
| `UnrealReader` | Binary primitive reader | Tied to parent stream | `ReadInt32()`, `ReadString()`, `ReadIndex()` |
| `UnrealWriter` | Binary primitive writer | Tied to parent stream | `WriteInt32()`, `WriteString()`, `WriteIndex()` |

The `IUnrealStream` interface provides version-aware reading operations. All streams share access to the parent `UnrealPackage` and its build configuration, enabling version-dependent deserialization logic throughout the system.

**Key Design Pattern:** The stream hierarchy uses the decorator pattern for endianness handling. When `BigEndianCode` is detected, a `BigEndianEncodedStream` wraps the base stream and reverses byte order on all read operations ([src/UnrealStream.cs:614-649]()).

**Sources:** [src/UnrealStream.cs:28-81](), [src/UnrealStream.cs:686-842](), [src/UnrealStream.cs:885-1025]()

---

## Object Loading Process

The object loading process is orchestrated by the `UObject.Load()` method, which follows a carefully sequenced initialization pattern:

```mermaid
sequenceDiagram
    participant Package as UnrealPackage
    participant Object as UObject
    participant Export as UExportTableItem
    participant Stream as UPackageStream
    participant Buffer as UObjectStream
    
    Package->>Object: Load()
    Object->>Object: Check if already loaded
    Object->>Export: Get SerialOffset & SerialSize
    Object->>Stream: LoadStream<UObjectStream>()
    Stream->>Stream: Seek(SerialOffset)
    Stream->>Stream: Read(buffer, SerialSize)
    Stream-->>Object: Return UObjectStream
    
    Object->>Buffer: Load(UObjectStream)
    Buffer->>Object: Deserialize()
    
    alt Has ObjectFlag.ClassDefaultObject
        Object->>Object: DeserializeClassDefault()
    else Normal Object
        Object->>Object: Deserialize()
    end
    
    Object->>Object: DeserializeNetIndex()
    Object->>Object: DeserializeProperties()
    
    Object->>Object: MaybeDisposeBuffer()
    Object-->>Package: Object loaded
```

### Load Phases

**Phase 1: Buffer Allocation** ([src/Core/Classes/UObject.cs:290-327]())
- Reads object's binary data from package stream at `ExportTable.SerialOffset`
- Allocates byte array of size `ExportTable.SerialSize`
- Creates `UObjectStream` wrapper with version context
- Handles optional decryption via `IBufferDecoder`

**Phase 2: Deserialization** ([src/Core/Classes/UObject.cs:244-274]())
- Invokes `Deserialize()` or `DeserializeClassDefault()` based on object flags
- Deserializes common object header fields (NetIndex, StateFrame)
- Calls type-specific deserialization logic (overridden in subclasses)
- Deserializes tagged properties for non-Class exports

**Phase 3: Cleanup** ([src/Core/Classes/UObject.cs:334-348]())
- Disposes buffer if object has no properties (optimization)
- Preserves buffer for objects with script properties or bytecode
- Marks object as `Deserialized` or `Errorlized`

**Sources:** [src/Core/Classes/UObject.cs:154-237](), [src/Core/Classes/UObject.cs:290-343]()

---

## Property Deserialization

Property deserialization transforms tagged binary property data into structured values. The system supports multiple tag formats that evolved across Unreal Engine versions:

### Tag Format Versions

```mermaid
graph LR
    UE1["UE1/UE2 Format<br/>Compact tag header<br/>1-byte info field"] --> UE3["UE3+ Format<br/>Verbose tag header<br/>Named type fields"]
    
    UE1 --> InfoByte["Info byte packing:<br/>bits 0-3: PropertyType<br/>bits 4-6: Size code<br/>bit 7: Array index flag"]
    
    UE3 --> NamedFields["Explicit fields:<br/>- Name (UName)<br/>- Type (string)<br/>- Size (int32)<br/>- ArrayIndex (int32)<br/>- Type-specific data"]
    
    InfoByte --> DeserializeTagUE1["DeserializeTagUE1()<br/>src/Core/Classes/UDefaultProperty.cs:331"]
    NamedFields --> DeserializeTagUE3["DeserializeTagUE3()<br/>src/Core/Classes/UDefaultProperty.cs:390"]
```

### Property Type Handling

The `UDefaultProperty` class deserializes property values based on their `PropertyType`:

| PropertyType | Binary Format | Deserialization Method | Example |
|--------------|--------------|----------------------|---------|
| `BoolProperty` | 1 byte (or tag flag) | Read byte, convert to `true`/`false` | [src/Core/Classes/UDefaultProperty.cs:644-660]() |
| `IntProperty` | 4 bytes | Read Int32 | [src/Core/Classes/UDefaultProperty.cs:714-720]() |
| `FloatProperty` | 4 bytes | Read Float | [src/Core/Classes/UDefaultProperty.cs:735-741]() |
| `StrProperty` | Length-prefixed | Read index (length), read string | [src/Core/Classes/UDefaultProperty.cs:662-668]() |
| `ObjectProperty` | Object index | Read index, resolve to UObject | [src/Core/Classes/UDefaultProperty.cs:774-778]() |
| `StructProperty` | Nested properties | Recursive property deserialization | [src/Core/Classes/UDefaultProperty.cs:779-827]() |
| `ArrayProperty` | Count + elements | Read count, deserialize each element | [src/Core/Classes/UDefaultProperty.cs:828-972]() |

**Property Tag Loop:** The deserialization loop continues until a `None` name is encountered, which signals the end of the property list ([src/Core/Classes/UObject.cs:561-575]()).

**Sources:** [src/Core/Classes/UDefaultProperty.cs:298-412](), [src/Core/Classes/UDefaultProperty.cs:629-972](), [src/UnrealTypes.cs:6-64]()

---

## Version-Dependent Deserialization

Version-dependent logic is pervasive throughout deserialization, as each Unreal Engine version and game build introduced binary format changes. The system uses two mechanisms to handle versioning:

### Version Check Mechanisms

**1. PackageObjectLegacyVersion Enum** ([src/Branch/PackageObjectLegacyVersion.cs:5-362]())

This enum defines version milestones where binary format changes occurred:

```csharp
// Example version checks from UObject.Deserialize()
if (_Buffer.Version >= (uint)PackageObjectLegacyVersion.TemplateDataAddedToUComponent) { ... }
if (_Buffer.Version < (uint)PackageObjectLegacyVersion.NetObjectCountAdded) { ... }
```

**2. EngineBranch Customization**

Game-specific variations are handled by `EngineBranch` subclasses that override deserialization logic. The branch is selected during package initialization based on version number and licensee version matching (see [Build Detection and GameBuild System](#5.1)).

### Common Version Conditionals

| Version Constant | Package Version | Change Description |
|-----------------|-----------------|-------------------|
| `RefactoredPropertyTags` | 223 | Property tags changed from compact to verbose format |
| `TemplateDataAddedToUComponent` | 224 | Components gained TemplateOwnerClass field |
| `NetObjectCountAdded` | 322 | NetIndex field added to exports |
| `ObjectFlagsSizeExpandedTo64Bits` | 195 | ObjectFlags changed from 32-bit to 64-bit |
| `NumberAddedToName` | 343 | UName gained instance number field |

**Conditional Compilation:** The codebase uses preprocessor directives for game-specific code paths (e.g., `#if BATMAN`, `#if BORDERLANDS2`) that cannot be determined at runtime ([src/Core/Classes/UObject.cs:380-389](), [src/Core/Classes/UDefaultProperty.cs:321-328]()).

**Sources:** [src/Branch/PackageObjectLegacyVersion.cs:5-362](), [src/Core/Classes/UObject.cs:373-555](), [src/Core/Classes/UDefaultProperty.cs:315-585]()

---

## Error Handling and Recording

The deserialization system implements defensive error handling to gracefully manage corrupt or unsupported package data:

### Exception Hierarchy

```mermaid
graph TD
    Exception["Exception (Base)"] --> DeserializationException["DeserializationException<br/>Deserialization failures"]
    Exception --> EndOfStreamException["EndOfStreamException<br/>Truncated data"]
    
    DeserializationException --> Caught1["Caught in UObject.Load()<br/>Sets Errorlized state"]
    EndOfStreamException --> Caught2["Caught in property/bytecode deserializers<br/>Aborts decompilation"]
    
    Caught1 --> ThrownException["UObject.ThrownException<br/>Stores exception"]
    Caught1 --> ExceptionPosition["UObject.ExceptionPosition<br/>Records position"]
    
    Caught1 --> LibServices["LibServices.LogService.SilentException()<br/>Logs without throwing"]
```

### Binary Metadata Recording

When compiled with `BINARYMETADATA` defined, the system records every deserialized field for debugging and inspection:

**Recording API:**
- `stream.Record(name, value)` - Records a field read
- `_Buffer.Record(nameof(fieldName), fieldName)` - Common pattern in deserialize methods
- `BinaryMetaData.AddField(field, value, offset, size)` - Underlying storage

The recorded metadata powers UE Explorer's "View Buffer" feature, showing the exact binary layout of each object.

**Sources:** [src/Core/Classes/UObject.cs:214-237](), [src/BinaryMetaData.cs:1-86](), [src/Core/Classes/UDefaultProperty.cs:163-170]()

---

## Deserialization Variations by Object Type

Different object types override `UObject.Deserialize()` to implement type-specific deserialization:

### Object Type Deserialization Table

| Object Type | Additional Data | Key Methods | File Reference |
|-------------|----------------|-------------|----------------|
| `UStruct` | Script bytecode, field children | `DeserializeScript()` | [src/Core/Classes/UStruct.cs]() |
| `UClass` | Defaults, interfaces, dependencies | `DeserializeProperties()` | [src/Core/Classes/UClass.cs]() |
| `UFunction` | Function flags, bytecode, parameters | `DeserializeScript()` | [src/Core/Classes/UFunction.cs]() |
| `UScriptStruct` | Struct flags | `StructFlags` field | [src/Core/Classes/UScriptStruct.cs:11-22]() |
| `UComponent` | Template data (owner, name) | `DeserializeTemplate()` | [src/Core/Classes/UObject.cs:401-411]() |
| `UPrimitiveComponent` | Component GUID | `ComponentGuid` field | [src/Engine/Classes/UPrimitiveComponent.cs:13-34]() |
| `UTexture` | Bulk texture data, mipmaps | `DeserializeMipMaps()` | [src/Core/Classes/UTexture.cs]() |

**Class-Default Objects:** Objects with the `ClassDefaultObject` flag follow a special deserialization path that skips header fields and jumps directly to property deserialization ([src/Core/Classes/UObject.cs:395-399]()).

**Sources:** [src/Core/Classes/UObject.cs:424-575](), [src/Core/Classes/UScriptStruct.cs:11-22](), [src/Engine/Classes/UPrimitiveComponent.cs:13-34]()

---

## Integration with Package Loading

Deserialization integrates with the broader package loading system through a coordinated initialization sequence:

```mermaid
sequenceDiagram
    participant Loader as UnrealLoader
    participant Package as UnrealPackage
    participant Stream as UPackageStream
    participant Table as UExportTableItem
    participant Object as UObject
    
    Loader->>Package: LoadPackage(path)
    Package->>Stream: new UPackageStream(path)
    Package->>Package: ReadSummary()
    Package->>Package: ReadTables()
    Note over Package: Names, Imports, Exports
    
    loop For each Export
        Package->>Object: new UObject(package, index)
        Package->>Table: Link to Table
        Table-->>Object: Metadata available
    end
    
    Note over Package: Object construction complete<br/>Deserialization is lazy
    
    alt User calls Object.Load()
        Object->>Object: Load()
        Object->>Stream: LoadStream()
        Object->>Object: Deserialize()
    end
```

**Lazy Loading:** Objects are constructed during table reading, but deserialization is deferred until `Load()` is explicitly called or the object is accessed. This allows selective loading of large packages ([src/Core/Classes/UObject.cs:142-143]()).

**Sources:** [src/Core/Classes/UObject.cs:128-152](), [src/Core/Tables/UExportTableItem.cs:338-513]()

---

# Page: Stream System

# Stream System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Benchmark/Program.cs](Benchmark/Program.cs)
- [Benchmark/UnrealStreamBenchmark.cs](Benchmark/UnrealStreamBenchmark.cs)
- [Test/upk/TestUC3/Make.bat](Test/upk/TestUC3/Make.bat)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Core/Types/UColor.cs](src/Core/Types/UColor.cs)
- [src/UnrealScript/PropertyDisplay.cs](src/UnrealScript/PropertyDisplay.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



## Purpose and Scope

The Stream System provides the binary I/O abstraction layer for reading and writing Unreal package data. It handles primitive type serialization, version-dependent encoding/decoding, endianness, and buffer management for all deserialization and serialization operations in UELib.

For object-level deserialization logic built on top of these streams, see [Object Deserialization](#3.2). For property-specific serialization, see [Property Deserialization](#3.3).

---

## Stream Architecture Overview

The stream system is organized as a layered hierarchy with specialized implementations for different contexts:

```mermaid
graph TB
    IUnrealArchive["IUnrealArchive<br/>Version metadata"]
    IUnrealStream["IUnrealStream<br/>Core stream interface"]
    
    UnrealReader["UnrealReader<br/>Primitive read operations"]
    UnrealWriter["UnrealWriter<br/>Primitive write operations"]
    
    UPackageFileStream["UPackageFileStream<br/>File stream with decoder support"]
    UPackageStream["UPackageStream<br/>Package-level file I/O"]
    UObjectStream["UObjectStream<br/>Object-level buffer I/O"]
    
    BigEndianEncodedStream["BigEndianEncodedStream<br/>Byte-order wrapper"]
    MemoryDecoderStream["MemoryDecoderStream<br/>Decryption wrapper"]
    
    IUnrealArchive -.."provides metadata to".-> UnrealReader
    IUnrealArchive -.."provides metadata to".-> UnrealWriter
    IUnrealStream -.."extends".-> IUnrealArchive
    
    IUnrealStream -.."implemented by".-> UPackageStream
    IUnrealStream -.."implemented by".-> UObjectStream
    
    UnrealReader -.."used by".-> UPackageStream
    UnrealWriter -.."used by".-> UPackageStream
    UnrealReader -.."used by".-> UObjectStream
    UnrealWriter -.."used by".-> UObjectStream
    
    UPackageFileStream -.."base of".-> UPackageStream
    
    BigEndianEncodedStream -.."wraps".-> UObjectStream
    MemoryDecoderStream -.."wraps".-> UObjectStream
    
    FileStream["FileStream<br/>.NET base stream"] -.."base of".-> UPackageFileStream
    MemoryStream["MemoryStream<br/>.NET base stream"] -.."base of".-> MemoryDecoderStream
```

**Sources:** [src/UnrealStream.cs:18-81](), [src/UnrealStream.cs:83-251](), [src/UnrealStream.cs:256-609](), [src/UnrealStream.cs:614-649](), [src/UnrealStream.cs:651-684](), [src/UnrealStream.cs:686-842](), [src/UnrealStream.cs:850-883](), [src/UnrealStream.cs:885-1050]()

---

## Core Interfaces

### IUnrealArchive

Provides version metadata required for version-dependent serialization decisions:

| Property | Type | Description |
|----------|------|-------------|
| `Package` | `UnrealPackage` | Reference to the owning package |
| `Version` | `uint` | Package version number |
| `LicenseeVersion` | `uint` | Licensee-specific version number |
| `UE4Version` | `uint` | UE4-specific version number |
| `BigEndianCode` | `bool` | Whether the package uses big-endian encoding |

**Sources:** [src/UnrealStream.cs:18-26]()

### IUnrealStream

Extends `IUnrealArchive` with stream I/O operations and specialized Unreal data type methods:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ReadObject<T>()` | `T` | Reads an object reference (as index) and resolves to `UObject` |
| `WriteObject<T>(T)` | `void` | Writes an object reference as an index |
| `ReadName()` | `UName` | Reads a name reference with version-specific encoding |
| `WriteName(UName)` | `void` | Writes a name reference with version-specific encoding |
| `Skip(int)` | `void` | Advances the position by specified bytes |
| `Read(byte[], int, int)` | `int` | Reads raw bytes into buffer |
| `Seek(long, SeekOrigin)` | `long` | Seeks to absolute or relative position |

The interface also exposes:
- `Position` and `Length` properties for stream navigation
- `AbsolutePosition` for tracking position within the entire package file
- `Decoder` for optional decryption/encoding support
- `Serializer` for version-specific serialization strategies

**Sources:** [src/UnrealStream.cs:28-81]()

---

## Reader and Writer Classes

### UnrealReader

`UnrealReader` handles primitive type deserialization with Unreal-specific encoding support:

```mermaid
graph LR
    UnrealReader["UnrealReader"]
    
    ReadString["ReadString(int)<br/>Length-prefixed strings"]
    ReadCompactIndex["ReadCompactIndex()<br/>1-5 byte compact integers"]
    ReadIndex["ReadIndex()<br/>Version-aware index"]
    ReadName["ReadName()<br/>UName with number"]
    ReadAnsi["ReadAnsi()<br/>Null-terminated ANSI"]
    ReadUnicode["ReadUnicode()<br/>Null-terminated Unicode"]
    
    UnrealReader --> ReadString
    UnrealReader --> ReadCompactIndex
    UnrealReader --> ReadIndex
    UnrealReader --> ReadName
    UnrealReader --> ReadAnsi
    UnrealReader --> ReadUnicode
```

#### Compact Index Encoding

Compact indices use variable-length encoding (1-5 bytes) for space efficiency. This format was deprecated starting with version 178 (UE3), after which indices are serialized as fixed 4-byte integers.

The compact format uses continuation bits:
- Bytes 0-5: Data bits (6 bits in first byte, 7 bits in subsequent bytes)
- Bit 6 of first byte: Continuation flag
- Bit 7 of first byte: Sign flag
- Bit 7 of subsequent bytes: Continuation flag

**Sources:** [src/UnrealStream.cs:421-458](), [src/UnrealStream.cs:462-477]()

#### String Serialization

Strings are serialized with a length prefix followed by character data:

| Length Value | Format | Character Size | Null Terminator |
|--------------|--------|----------------|-----------------|
| Positive | ANSI | 1 byte | Yes (1 byte) |
| Negative | Unicode (UTF-16) | 2 bytes | Yes (2 bytes) |

The length includes the null terminator. For Unicode strings, the absolute value of the negative length is used.

**Special Cases:**
- **ShadowStrike (LicenseeVersion ≥ 175)**: Characters are XOR-encrypted with absolute position
- **BioShock (Version ≥ 135)**: Length sign is inverted
- **Big-endian packages**: Strings are read byte-by-byte instead of bulk reading

**Sources:** [src/UnrealStream.cs:285-367](), [src/UnrealStream.cs:371-383]()

#### Name Serialization

Names are serialized as an index into the name table, plus an optional instance number:

| Package Version | Format |
|-----------------|--------|
| < 343 | Index only (number always -1) |
| ≥ 343 | Index + (Number + 1) as Int32 |

**Special Cases:**
- **R6Vegas / Lead**: Packed into single Int32 (18 bits index, 14 bits number)
- **ShadowStrike**: Includes an additional external index field
- **BioShock**: Number field present regardless of version

**Sources:** [src/UnrealStream.cs:484-519](), [src/UnrealStream.cs:524-558]()

### UnrealWriter

`UnrealWriter` provides the inverse operations for serialization:

| Method | Description |
|--------|-------------|
| `WriteString(string)` | Writes length-prefixed ANSI or Unicode string (auto-detects) |
| `WriteAnsi(string)` | Writes null-terminated ANSI string |
| `WriteUnicode(string)` | Writes null-terminated Unicode string |
| `WriteCompactIndex(int)` | Writes 1-5 byte compact index |
| `WriteIndex(int)` | Writes version-aware index (compact or Int32) |
| `WriteName(UName)` | Writes name reference with version-specific encoding |

**Sources:** [src/UnrealStream.cs:83-251]()

---

## Stream Types

### UPackageStream

`UPackageStream` is the primary file-level stream used to read the package file itself:

```mermaid
graph TB
    File["Package File<br/>.upk, .u, .uasset"]
    UPackageFileStream["UPackageFileStream<br/>FileStream + Decoder"]
    UPackageStream["UPackageStream<br/>IUnrealStream implementation"]
    BigEndianCheck["BigEndianCode Check<br/>Wraps in BigEndianEncodedStream"]
    UnrealReader["UnrealReader"]
    UnrealWriter["UnrealWriter"]
    Package["UnrealPackage"]
    
    File -->|"Open"| UPackageFileStream
    UPackageFileStream -->|"Initialize"| UPackageStream
    UPackageStream -->|"PostInit()"| BigEndianCheck
    BigEndianCheck -->|"Create"| UnrealReader
    BigEndianCheck -->|"Create"| UnrealWriter
    UPackageStream -.->|"Reads tables"| Package
    Package -.->|"References"| UPackageStream
```

Key responsibilities:
- Opens the package file using `FileStream` with read-write sharing
- Detects and handles big-endian encoding via signature check
- Applies optional `IBufferDecoder` for encrypted packages
- Provides `UnrealReader` and `UnrealWriter` instances
- Implements `ReadObject<T>()` by resolving indices through the package's object tables

**Big-Endian Handling:**
When `BigEndianCode` is true (detected via `0x0E000000` signature), all multi-byte reads automatically reverse byte order.

**Sources:** [src/UnrealStream.cs:686-842](), [src/UnrealStream.cs:793-824]()

### UObjectStream

`UObjectStream` is used for object-level deserialization, wrapping a buffer containing an individual exported object's data:

```mermaid
graph LR
    UPackageStream["UPackageStream<br/>Package file stream"]
    ExportTable["UExportTableItem<br/>SerialOffset, SerialSize"]
    BufferAlloc["Allocate byte[SerialSize]"]
    ReadBuffer["Read from SerialOffset"]
    
    MemoryStream["MemoryStream<br/>In-memory buffer"]
    DecoderCheck{"Decoder?"}
    MemoryDecoderStream["MemoryDecoderStream<br/>Decrypting wrapper"]
    BigEndianCheck{"BigEndianCode?"}
    BigEndianEncodedStream["BigEndianEncodedStream<br/>Endian wrapper"]
    
    UObjectStream["UObjectStream<br/>Object-specific stream"]
    UnrealReader["UnrealReader"]
    UnrealWriter["UnrealWriter"]
    
    UPackageStream --> ExportTable
    ExportTable --> BufferAlloc
    BufferAlloc --> ReadBuffer
    ReadBuffer --> MemoryStream
    
    MemoryStream --> DecoderCheck
    DecoderCheck -->|"Yes"| MemoryDecoderStream
    DecoderCheck -->|"No"| BigEndianCheck
    MemoryDecoderStream --> BigEndianCheck
    
    BigEndianCheck -->|"Yes"| BigEndianEncodedStream
    BigEndianCheck -->|"No"| UObjectStream
    BigEndianEncodedStream --> UObjectStream
    
    UObjectStream --> UnrealReader
    UObjectStream --> UnrealWriter
```

Key features:
- Constructed from a byte buffer extracted at `ExportTable.SerialOffset`
- Tracks `AbsolutePosition` = local position + `_Origin` (the object's offset in the package)
- Automatically wraps with `BigEndianEncodedStream` if the package is big-endian
- Optionally wraps with `MemoryDecoderStream` if a decoder is present
- Provides the same `ReadObject<T>()` and `ReadName()` interface as `UPackageStream`

**Sources:** [src/UnrealStream.cs:885-1050](), [src/Core/Classes/UObject.cs:290-327]()

---

## Special Stream Wrappers

### BigEndianEncodedStream

A `Stream` wrapper that automatically reverses byte order on all read and write operations:

```csharp
public override int Read(byte[] buffer, int index, int count)
{
    int byteCount = baseStream.Read(buffer, index, count);
    Array.Reverse(buffer, 0, byteCount);
    return byteCount;
}
```

This wrapper is transparently inserted when `UPackageStream` detects the big-endian signature (`0x0E000000`), ensuring all subsequent reads are automatically byte-swapped.

**Sources:** [src/UnrealStream.cs:614-649]()

### MemoryDecoderStream

A `MemoryStream` wrapper that applies an `IBufferDecoder` to decrypt data on read:

```csharp
public override int Read(byte[] buffer, int index, int count)
{
    long absolutePosition = Position + origin;
    int byteCount = base.Read(buffer, index, count);
    decoder.DecodeRead(absolutePosition, buffer, index, count);
    return byteCount;
}
```

The decoder receives the absolute position within the package file, allowing position-dependent decryption schemes (e.g., Huxley).

**Sources:** [src/UnrealStream.cs:850-883]()

---

## Stream Usage in Object Deserialization

The typical flow for deserializing an object:

```mermaid
sequenceDiagram
    participant Client
    participant UObject
    participant LoadStreamT as "UObject.LoadStream<T>()"
    participant UPackageStream
    participant UObjectStream
    participant Load as "UObject.Load()"
    participant Deserialize as "UObject.Deserialize()"
    
    Client->>UObject: Load<UObjectStream>()
    UObject->>LoadStreamT: Call LoadStream<T>()
    LoadStreamT->>UPackageStream: Seek(ExportTable.SerialOffset)
    LoadStreamT->>UPackageStream: Read(buffer, SerialSize)
    LoadStreamT->>UObjectStream: new UObjectStream(stream, buffer, origin)
    UObjectStream-->>LoadStreamT: Return stream
    LoadStreamT-->>UObject: Return stream
    UObject->>Load: Load(objectStream)
    Load->>Deserialize: Deserialize()
    Note over Deserialize: Reads properties, bytecode, etc.<br/>using objectStream
    Deserialize-->>Load: Complete
    Load->>UObject: MaybeDisposeBuffer()
    Note over UObject: Disposes stream if no script properties
```

**Stream Lifecycle:**
1. `UObject.Load<T>()` calls `LoadStream<T>()` to create the object's stream
2. `LoadStream<T>()` allocates a buffer and reads from the package stream at `ExportTable.SerialOffset`
3. Creates a `UObjectStream` wrapping the buffer (with optional decoder/endian wrappers)
4. `Load(UObjectStream)` calls `Deserialize()` which reads from the stream
5. After deserialization, `MaybeDisposeBuffer()` disposes the stream unless the object has script properties that may need re-reading

**Sources:** [src/Core/Classes/UObject.cs:154-237](), [src/Core/Classes/UObject.cs:244-274](), [src/Core/Classes/UObject.cs:281-327](), [src/Core/Classes/UObject.cs:334-343]()

---

## Buffer Management

### Buffer Allocation and Lifecycle

Each exported object gets its own `UObjectStream` buffer:

| Step | Method | Description |
|------|--------|-------------|
| 1 | `LoadStream<T>()` | Allocates `byte[ExportTable.SerialSize]` |
| 2 | Package stream read | Fills buffer from `ExportTable.SerialOffset` |
| 3 | Decoder application | Optional decryption via `MemoryDecoderStream` |
| 4 | Stream construction | Wraps buffer in `UObjectStream` (+ endian wrapper) |
| 5 | Deserialization | Object reads from its stream |
| 6 | `MaybeDisposeBuffer()` | Disposes stream if `CanDisposeBuffer()` returns true |

**Buffer Retention:**
Buffers are retained (not disposed) when:
- The object has script properties (`Properties.Count > 0`)
- The object is of type `UnknownObject` (always retained)
- The object is currently deserializing

This allows deferred operations like decompilation to access the original buffer later.

**Sources:** [src/Core/Classes/UObject.cs:290-327](), [src/Core/Classes/UObject.cs:329-343](), [src/Core/Classes/UObject.cs:345-348]()

### On-Demand Loading

The buffer can be lazy-loaded when needed:

```csharp
internal UObjectStream LoadBuffer()
{
    return _Buffer ??= LoadStream<UObjectStream>(Package.Stream);
}
```

This is used by operations like property decompilation that may occur long after initial deserialization.

**Sources:** [src/Core/Classes/UObject.cs:329-332]()

---

## Position Tracking

The stream system maintains two position concepts:

### Relative Position

The `Position` property on `UObjectStream` represents the offset within the object's buffer:
- Ranges from 0 to `ExportTable.SerialSize`
- Used for most read/write operations
- Automatically managed by `Seek()` and `Read()` operations

### Absolute Position

The `AbsolutePosition` property represents the position within the entire package file:
- Calculated as `Position + _Origin` where `_Origin` is `ExportTable.SerialOffset`
- Required for position-dependent operations like:
  - Decoder functions that need the file position
  - Recording metadata about where data was read
  - Encryption schemes based on file position (e.g., ShadowStrike XOR)

**Sources:** [src/UnrealStream.cs:958-965]()

---

## Extension Methods

The stream system includes numerous extension methods (defined in `IUnrealStreamExtensions`) for convenient I/O:

| Category | Methods |
|----------|---------|
| **Primitive I/O** | `Read<T>(out T)`, `Write(T)`, `ReadByte()`, `WriteByte()` |
| **Index I/O** | `ReadIndex()`, `WriteIndex()`, `ReadObjectIndex()`, `WriteObjectIndex()` |
| **String I/O** | `ReadString()`, `WriteString()`, `ReadAnsi()`, `WriteAnsi()` |
| **Name I/O** | `ReadName()`, `WriteName()`, `ReadNameReference()`, `WriteNameReference()` |
| **Object I/O** | `ReadObject()`, `WriteObject()`, `ReadClass<T>()`, `WriteClass()` |
| **Struct I/O** | `ReadStruct<T>(out T)`, `WriteStruct<T>(ref T)`, `ReadStructMarshal<T>()` |
| **Array I/O** | `ReadArray<T>(out T[])`, `WriteArray<T>(T[])` |
| **Bulk Data** | `ReadBulkData()`, `WriteBulkData()` |

These extensions provide type-safe, version-aware serialization for all common Unreal data types.

**Sources:** [src/UnrealStream.cs:1054-2000+]()

---

## Performance Considerations

The stream system is performance-critical as all deserialization flows through it:

### Optimizations

1. **Bulk Reading**: When not big-endian, strings read entire byte arrays in one operation
2. **Agnostic Reading**: `EndianAgnosticRead()` bypasses endian reversal when unnecessary
3. **Inline Methods**: Critical paths use `[MethodImpl(MethodImplOptions.AggressiveInlining)]`
4. **Buffer Pooling**: Reuses index read buffers (`byte[5]` for compact indices)

### Benchmark Results

Representative stream operation performance (from benchmarks):

| Operation | Mean Time |
|-----------|-----------|
| Read compact index (1 byte) | ~20-30 ns |
| Read compact index (2 bytes) | ~30-40 ns |
| Read compact index (3 bytes) | ~40-50 ns |
| Read string | Variable (depends on length) |
| Read struct (marshal) | ~16 ns |
| Read struct (field-by-field) | ~38 ns |

**Sources:** [Benchmark/UnrealStreamBenchmark.cs:1-138]()

---

## Summary

The Stream System provides a robust, version-aware abstraction for all binary I/O in UELib:

- **Core Interfaces**: `IUnrealArchive` and `IUnrealStream` define the contract
- **Reader/Writer**: `UnrealReader` and `UnrealWriter` handle primitive operations with Unreal-specific encoding
- **Stream Types**: `UPackageStream` for package files, `UObjectStream` for object buffers
- **Special Wrappers**: `BigEndianEncodedStream` and `MemoryDecoderStream` handle encoding variants
- **Buffer Management**: Efficient allocation, optional retention, and disposal strategies
- **Position Tracking**: Dual position model for relative and absolute addressing

All higher-level deserialization operations (objects, properties, bytecode) are built on top of this stream foundation.

**Sources:** [src/UnrealStream.cs:1-2000+](), [src/Core/Classes/UObject.cs:82-343]()

---

# Page: Object Deserialization

# Object Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



Object deserialization is the process of reconstructing `UObject` instances from their binary representation in package files. This page covers the mechanics of loading object data from export table entries, creating object streams, and invoking type-specific deserialization logic.

For details about the underlying stream system, see [Stream System](#3.1). For property-specific deserialization, see [Property Deserialization](#3.3). For bytecode deserialization within `UStruct` objects, see [Bytecode Deserialization](#3.4). For the object hierarchy and type system, see [Object Model and Hierarchy](#2.2).

## Overview

Object deserialization occurs in two phases:

1. **Stream Loading**: Creating a `UObjectStream` that wraps the object's serialized data from the package stream
2. **Data Deserialization**: Reading and interpreting the binary data according to the object's type and package version

The deserialization process is version-aware and game-specific, with conditional logic based on `PackageObjectLegacyVersion` and build detection.

Sources: [src/Core/Classes/UObject.cs:139-344]()

## Entry Points

### Load Methods

```mermaid
graph TB
    User["User Code"] --> LoadDefault["Load()"]
    User --> LoadTyped["Load&lt;T&gt;()"]
    User --> LoadStream["Load(UObjectStream)"]
    
    LoadDefault --> CreateStream["LoadStream&lt;UObjectStream&gt;()"]
    LoadTyped --> CreateStream
    
    CreateStream --> Buffer["Create byte buffer<br/>from ExportTable"]
    Buffer --> Stream["Instantiate T : UObjectStream"]
    Stream --> Deserialize["Load(UObjectStream)"]
    
    LoadStream --> Deserialize
    
    Deserialize --> CheckClassDefault{"ObjectFlags has<br/>ClassDefaultObject?"}
    CheckClassDefault -->|Yes| DeserializeCD["DeserializeClassDefault()"]
    CheckClassDefault -->|No| DeserializeNormal["Deserialize()"]
    
    DeserializeCD --> Done["Mark Deserialized"]
    DeserializeNormal --> Done
    Done --> MaybeDispose["MaybeDisposeBuffer()"]
```

**Diagram: Object Loading Flow**

The main entry point is `UObject.Load<T>()`, which loads an export object from the package stream. The generic type parameter `T` specifies the stream type to use (typically `UObjectStream` or `UObjectRecordStream` for debugging).

Key methods:
- `Load()` - Uses `UObjectStream` by default
- `Load<T>()` - Allows specifying a custom stream type
- `Load(UObjectStream)` - Accepts a pre-created stream
- `LoadStream<T>()` - Creates and returns the object stream without deserializing

Sources: [src/Core/Classes/UObject.cs:154-327]()

### Pre-Deserialization Checks

Before deserialization begins, several validation checks occur:

```mermaid
graph TB
    Start["Load() Called"] --> CheckExport{"PackageIndex > 0?"}
    CheckExport -->|No| LogError["Log error:<br/>Non-export object"]
    CheckExport -->|Yes| CheckTable{"ExportTable exists?"}
    
    CheckTable -->|No| MarkDone["Mark as Deserialized<br/>(empty object)"]
    CheckTable -->|Yes| CheckSize{"SerialSize > 0?"}
    
    CheckSize -->|No| MarkDone
    CheckSize -->|Yes| CheckState{"Already Deserializing?"}
    
    CheckState -->|Yes| ThrowError["Throw DeserializationException"]
    CheckState -->|No| LoadSuper["Load Super if UStruct"]
    
    LoadSuper --> CreateStream["Create UObjectStream"]
    LogError --> Return["Return"]
    MarkDone --> Return
    ThrowError --> Return
```

**Diagram: Pre-Deserialization Validation**

Objects must be exports (positive package index), have a valid export table entry, and have non-zero serialized size. Import objects and "None" objects cannot be deserialized.

Sources: [src/Core/Classes/UObject.cs:166-236]()

## Stream Creation and Buffer Management

### Object Stream Creation

```mermaid
graph TB
    LoadStream["LoadStream&lt;T&gt;()"] --> GetMetadata["Read ExportTable metadata<br/>SerialOffset, SerialSize"]
    GetMetadata --> AllocBuffer["Allocate byte[SerialSize]"]
    
    AllocBuffer --> CheckDecoder{"Package has Decoder?"}
    CheckDecoder -->|Yes| ReadEncrypted["Read encrypted bytes<br/>into buffer"]
    CheckDecoder -->|No| ReadDirect["Read bytes directly<br/>into buffer"]
    
    ReadEncrypted --> CreateDecoder["new MemoryDecoderStream()<br/>with Decoder"]
    ReadDirect --> CreateMemory["new MemoryStream()<br/>with buffer"]
    
    CreateDecoder --> InstantiateStream["new T(packageStream,<br/>baseStream, offset)"]
    CreateMemory --> InstantiateStream
    
    InstantiateStream --> Return["Return T"]
```

**Diagram: Object Stream Creation Process**

The `LoadStream<T>()` method creates a stream wrapper around the object's serialized data. For encrypted packages, a `MemoryDecoderStream` is created with the package's `IBufferDecoder`. The object offset is preserved for absolute position tracking.

Sources: [src/Core/Classes/UObject.cs:290-327]()

### Buffer Lifecycle

Object buffers are created on-demand and disposed automatically when no longer needed:

| State | Buffer Status | Conditions |
|-------|---------------|------------|
| Not Loaded | `_Buffer == null` | Initial state |
| Loading | `_Buffer != null`, `Deserializing` flag set | During `Load()` |
| Loaded with Properties | `_Buffer != null` | `Properties.Count > 0` |
| Loaded without Properties | `_Buffer == null` | Disposed after deserialization |

The buffer is retained if the object has properties, as they may need lazy access to the buffer during property deserialization or decompilation.

Sources: [src/Core/Classes/UObject.cs:329-348]()

## Deserialization Pipeline

### Main Deserialization Flow

```mermaid
flowchart TD
    Start["Load(UObjectStream)"] --> AssignBuffer["_Buffer = stream"]
    AssignBuffer --> CheckCDO{"ObjectFlags has<br/>ClassDefaultObject?"}
    
    CheckCDO -->|Yes| CDOPath["DeserializeClassDefault()"]
    CheckCDO -->|No| NormalPath["Deserialize()"]
    
    CDOPath --> DeserNetIdx1["DeserializeNetIndex()"]
    DeserNetIdx1 --> DeserProps1["DeserializeProperties()"]
    DeserProps1 --> Assert
    
    NormalPath --> CheckStack{"ObjectFlags has<br/>HasStack?"}
    CheckStack -->|Yes| ReadStateFrame["Read StateFrame"]
    CheckStack -->|No| CheckTemplate
    
    ReadStateFrame --> CheckTemplate{"Is UComponent<br/>and IsTemplate()?"}
    CheckTemplate -->|Yes| ReadTemplate["Read TemplateOwnerClass<br/>and TemplateName"]
    CheckTemplate -->|No| DeserNetIdx2
    
    ReadTemplate --> DeserNetIdx2["DeserializeNetIndex()"]
    DeserNetIdx2 --> CheckClass{"ExportTable.ClassIndex<br/>== 0?"}
    
    CheckClass -->|Yes| Return["Return (no props)"]
    CheckClass -->|No| DeserProps2["DeserializeProperties()"]
    
    DeserProps2 --> CheckUE4{"UE4Version > 0?"}
    CheckUE4 -->|Yes| ReadGuid["Read ObjectGuid<br/>if shouldSerializeGuid"]
    CheckUE4 -->|No| Assert
    
    ReadGuid --> Assert["Assert Position<br/>== Length"]
    Assert --> Return
```

**Diagram: Deserialization Pipeline**

The deserialization process branches based on whether the object is a `ClassDefaultObject`. All objects deserialize their net index and properties, but the specific order and additional data varies by type.

Sources: [src/Core/Classes/UObject.cs:244-575]()

### Version-Dependent Logic

Deserialization is heavily version-dependent. Key version checks include:

```mermaid
graph TB
    subgraph "Version Checks"
        V1["Version &lt; NetObjectCountAdded<br/>Skip NetIndex"]
        V2["Version >= TemplateDataAddedToUComponent<br/>Read Template Data"]
        V3["Version >= Release62<br/>Different structure"]
        V4["UE4Version > 0<br/>Read ObjectGuid"]
    end
    
    subgraph "Build-Specific"
        B1["Build == Flesh<br/>Read LinkedData"]
        B2["Build == Batman2<br/>Skip NetIndex"]
        B3["Build == Vengeance<br/>Read Header Data"]
    end
    
    subgraph "Flag-Based"
        F1["HasStack Flag<br/>Read StateFrame"]
        F2["ClassDefaultObject Flag<br/>DeserializeClassDefault()"]
        F3["ConsoleCooked<br/>Skip editor data"]
    end
```

**Diagram: Conditional Deserialization Logic**

Version checks use `PackageObjectLegacyVersion` enum values, while build-specific logic uses `UnrealPackage.GameBuild.BuildName` comparisons. Preprocessor directives like `#if BATMAN` guard game-specific code.

Sources: [src/Core/Classes/UObject.cs:373-554](), [src/Branch/PackageObjectLegacyVersion.cs:1-362]()

## ClassDefault Objects

### ClassDefault Deserialization Path

ClassDefault objects are special instances that store default property values for a class. They follow a simplified deserialization path:

```mermaid
graph LR
    DeserializeClassDefault["DeserializeClassDefault()"] --> NetIdx["DeserializeNetIndex()"]
    NetIdx --> Props["DeserializeProperties()"]
    Props --> Done["Complete"]
```

**Diagram: ClassDefault Deserialization**

ClassDefault objects only deserialize their net index (if applicable) and properties. They skip all structural data like `StateFrame`, template information, and UE4 GUIDs.

Sources: [src/Core/Classes/UObject.cs:395-399]()

### Template Objects

Components may be serialized as templates, storing additional metadata:

```mermaid
graph TB
    CheckTemplate["IsTemplate()?"] --> ReadOwner["Read TemplateOwnerClass<br/>(UClass reference)"]
    ReadOwner --> CheckVersion{"Version &lt;<br/>ClassDefaultCheckAddedToTemplateName?"}
    CheckVersion -->|Yes| ReadName["Read TemplateName<br/>(UName)"]
    CheckVersion -->|No| SkipName["Skip TemplateName"]
    ReadName --> Continue["Continue deserialization"]
    SkipName --> Continue
```

**Diagram: Template Data Deserialization**

Template data appears in objects marked with the `TemplateObject` flag or whose outer has that flag. This data links the component to its owning class.

Sources: [src/Core/Classes/UObject.cs:401-422]()

## Type-Specific Deserialization

### Deserialization Hierarchy

```mermaid
graph TB
    UObject["UObject::Deserialize()"] --> UField["UField::Deserialize()"]
    UField --> UStruct["UStruct::Deserialize()"]
    UStruct --> UState["UState::Deserialize()"]
    UStruct --> UFunction["UFunction::Deserialize()"]
    UState --> UClass["UClass::Deserialize()"]
    
    UObject -.->|"Properties"| DeserProps["DeserializeProperties()"]
    UStruct -.->|"Bytecode"| ByteCode["ByteCodeManager.Deserialize()"]
    
    UField -.-> NextField["Read NextField"]
    UStruct -.-> Children["Read Children"]
    UStruct -.-> ScriptData["Read ScriptText, Line, TextPos"]
```

**Diagram: Type Hierarchy and Deserialization Chain**

Each class in the hierarchy calls `base.Deserialize()` to deserialize parent data, then adds its own fields. The order of operations is critical for correct deserialization.

Key deserialization methods by type:

| Type | Additional Data | Key Fields |
|------|----------------|------------|
| `UObject` | Properties, NetIndex, StateFrame | `Properties`, `NetIndex`, `StateFrame` |
| `UField` | Next field link | `NextField` |
| `UStruct` | Children, script data, bytecode | `Children`, `ScriptText`, `Line`, `TextPos`, `ByteScriptSize` |
| `UState` | Function map, masks | `FuncMap`, `ProbeMask`, `LabelTableOffset`, `StateFlags` |
| `UFunction` | Function flags, native token | `FunctionFlags`, `NativeToken`, `RepOffset`, `FriendlyName` |
| `UClass` | Class flags, dependencies, interfaces | `ClassFlags`, `ClassGuid`, `Within`, `PackageImportNames`, `ImplementedInterfaces` |
| `UProperty` | Property flags, array dimension | `ArrayDim`, `PropertyFlags`, `CategoryName`, `RepOffset` |

Sources: [src/Core/Classes/UObject.cs:424-555](), [src/Core/Classes/UStruct.cs:76-298](), [src/Core/Classes/UState.cs:58-132](), [src/Core/Classes/UFunction.cs:46-181](), [src/Core/Classes/UClass.cs:145-689](), [src/Core/Classes/Props/UProperty.cs:69-455]()

### Property Deserialization

```mermaid
graph TB
    DeserProps["DeserializeProperties()"] --> Init["Default = this<br/>Properties = new Collection()"]
    Init --> Loop["while (true)"]
    Loop --> CreateTag["tag = new UDefaultProperty(Default)"]
    CreateTag --> Deser["tag.Deserialize()"]
    Deser --> CheckEnd{"tag indicates<br/>end of properties?"}
    CheckEnd -->|No| Add["Properties.Add(tag)"]
    Add --> Loop
    CheckEnd -->|Yes| Done["Return"]
```

**Diagram: Property Deserialization Loop**

Properties are deserialized in a loop, reading tag-value pairs until a terminating tag is encountered. Each property references the `Default` object to resolve inherited properties.

Sources: [src/Core/Classes/UObject.cs:557-575]()

## Error Handling and State Management

### Deserialization State Machine

```mermaid
stateDiagram-v2
    [*] --> Undeserialized: Initial
    Undeserialized --> Deserializing: Load() called
    Deserializing --> Deserialized: Success
    Deserializing --> Errorlized: Exception thrown
    Deserializing --> Undeserialized: Already deserializing error
    
    Deserialized --> [*]
    Errorlized --> [*]
```

**Diagram: Object Deserialization States**

The `DeserializationState` flags track the object's loading status. Key states:

- **Undeserialized** (0): Not yet loaded
- **Deserializing** (0x04): Currently loading
- **Deserialized** (0x01): Successfully loaded
- **Errorlized** (0x02): Failed with exception

Sources: [src/Core/Classes/UObject.cs:108-121]()

### Exception Handling

```mermaid
graph TB
    TryLoad["try: Load(stream)"] --> SetFlag["DeserializationState |= Deserializing"]
    SetFlag --> CallDeser["Deserialize() or DeserializeClassDefault()"]
    CallDeser --> Success["DeserializationState |= Deserialized"]
    Success --> Finally
    
    CallDeser -.->|Exception| Catch["catch (DeserializationException)"]
    Catch --> SetError["DeserializationState |= Errorlized"]
    SetError --> SaveEx["ThrownException = exception<br/>ExceptionPosition = stream.Position"]
    SaveEx --> LogEx["LogService.SilentException()"]
    LogEx --> Finally["finally: ClearDeserializingFlag<br/>MaybeDisposeBuffer()"]
    
    Finally --> Return["Return"]
```

**Diagram: Error Handling Flow**

Deserialization exceptions are caught, logged, and stored on the object. The buffer is disposed in the `finally` block to prevent resource leaks. The position where the error occurred is recorded for debugging.

Key error handling members:

- `ThrownException`: The caught exception
- `ExceptionPosition`: Stream position when error occurred
- `DeserializationState`: Includes `Errorlized` flag

Sources: [src/Core/Classes/UObject.cs:214-234]()

## Stream Interfaces and Reading

### IUnrealStream Methods

The `UObjectStream` (which implements `IUnrealStream`) provides version-aware reading methods:

| Method | Purpose | Version Logic |
|--------|---------|---------------|
| `ReadIndex()` | Read compact or 32-bit index | < 178: compact, >= 178: int32 |
| `ReadName()` | Read name reference | < 343: no number, >= 343: with number |
| `ReadObject<T>()` | Read object reference | Resolves package index to `UObject` |
| `ReadString()` | Read length-prefixed string | Handles ANSI/Unicode, decryption |
| `ReadCompactIndex()` | Read 1-5 byte index | Variable-length encoding |

The stream maintains context about the package version, licensee version, UE4 version, and build, allowing it to adjust reading logic automatically.

Sources: [src/UnrealStream.cs:28-81](), [src/UnrealStream.cs:256-518]()

### Absolute Position Tracking

For debugging and encryption, streams track both relative and absolute positions:

- `Position`: Position within the object buffer
- `AbsolutePosition`: Position within the package file

This distinction is important for encryption schemes that depend on the file offset, such as in ShadowStrike builds.

Sources: [src/UnrealStream.cs:41-45]()

## Performance Considerations

### Buffer Disposal Strategy

Buffers are automatically disposed when safe to free memory:

```csharp
protected virtual bool CanDisposeBuffer()
{
    return Properties.Count == 0;
}
```

Objects with properties retain their buffer because property values may be lazily deserialized during decompilation. Objects without properties immediately dispose their buffer.

Sources: [src/Core/Classes/UObject.cs:345-348]()

### Lazy Loading

Objects are loaded on-demand. Deserialization only occurs when:

1. `Load()` or `Load<T>()` is explicitly called
2. The object is referenced during another object's deserialization

This lazy loading strategy minimizes memory usage when working with large packages where only a subset of objects are needed.

Sources: [src/Core/Classes/UObject.cs:154-237]()

## Summary

Object deserialization in UELib is a multi-stage process:

1. **Validation**: Check that the object is an export with valid metadata
2. **Stream Creation**: Create a `UObjectStream` wrapping the object's byte buffer
3. **Deserialization**: Invoke type-specific `Deserialize()` methods with version logic
4. **Property Reading**: Parse tag-value property pairs
5. **Buffer Management**: Dispose buffer if no properties exist

The system handles version differences through conditional checks against `PackageObjectLegacyVersion`, game-specific logic via build detection, and type-specific deserialization through inheritance hierarchy. Error handling captures exceptions and preserves debugging information while ensuring resources are properly released.

Sources: [src/Core/Classes/UObject.cs:1-700](), [src/UnrealStream.cs:1-600](), [src/Core/Tables/UExportTableItem.cs:1-500]()

---

# Page: Property Deserialization

# Property Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BinaryMetaData.cs](src/BinaryMetaData.cs)
- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UDefaultProperty.cs](src/Core/Classes/UDefaultProperty.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Classes/UObjectDecompiler.cs](src/Core/Classes/UObjectDecompiler.cs)
- [src/Engine/Classes/UPrimitiveComponent.cs](src/Engine/Classes/UPrimitiveComponent.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealTypes.cs](src/UnrealTypes.cs)

</details>



Property deserialization is the process of reading default property values from binary package data. This system handles the serialized default properties found in `defaultproperties` blocks and component definitions, converting binary property tags and their values into structured data that can be queried or decompiled back to UnrealScript.

**Scope**: This page covers the property tag format, the `UDefaultProperty` class, and value deserialization logic. For general object loading, see [Object Deserialization](#3.2). For property *declaration* decompilation (e.g., `var int MyVar;`), see [Property Decompilation](#4.3).

---

## Property Tag Concept

Default properties are stored as a sequence of **property tags** in an object's serialized data. Each tag consists of:

1. **Metadata** - Property name, type, size, and array index
2. **Value** - The actual data bytes for that property

The tag format varies significantly between Unreal Engine versions, with a major refactoring occurring between UE1 and UE2/UE3.

```mermaid
graph LR
    ObjectBuffer["Object Buffer<br/>(Binary Data)"]
    TagLoop["Tag Loop"]
    TagMeta["Tag Metadata"]
    TagValue["Tag Value"]
    PropertyList["Properties List"]
    
    ObjectBuffer --> TagLoop
    TagLoop --> TagMeta
    TagMeta --> TagValue
    TagValue --> PropertyList
    TagLoop --> TagLoop
    TagMeta -.NoneTag.-> PropertyList
    
    TagMeta -.contains.-> Name["Name<br/>(UName)"]
    TagMeta -.contains.-> Type["Type<br/>(PropertyType)"]
    TagMeta -.contains.-> Size["Size<br/>(int)"]
    TagMeta -.contains.-> ArrayIndex["ArrayIndex<br/>(int)"]
```

**Diagram**: Property tag deserialization flow

Sources: [src/Core/Classes/UDefaultProperty.cs:298-312]()

---

## Tag Format Evolution

### UE1 Format (Version < 120)

UE1 uses a **packed binary format** where property metadata is encoded using bit fields and variable-length integers.

| Field | Format | Description |
|-------|--------|-------------|
| Name | `UName` | Property name reference |
| Info Byte | `byte` | Packed: Type (4 bits), Size (3 bits), ArrayIndex flag (1 bit) |
| Type-Specific Data | Variable | E.g., struct name for `StructProperty` |
| Size | Variable | 1, 2, 4, 12, 16 bytes, or length-prefixed |
| ArrayIndex | Variable | Only if bit set in Info Byte |
| Value | `Size` bytes | Property value data |

```mermaid
graph TB
    subgraph "UE1 Tag Structure"
        Name1["UName<br/>(Name)"]
        InfoByte["Info Byte<br/>0xXY"]
        TypeData1["Type-Specific<br/>(optional)"]
        Value1["Value<br/>(Size bytes)"]
        
        Name1 --> InfoByte
        InfoByte --> TypeData1
        TypeData1 --> Value1
        
        InfoByte -.bits 0-3.-> Type1["Type<br/>(PropertyType)"]
        InfoByte -.bits 4-6.-> SizePack["Size Pack<br/>(0-7)"]
        InfoByte -.bit 7.-> ArrayFlag["Array Index<br/>Flag"]
    end
```

**Diagram**: UE1 tag structure with bit-packed metadata

The `DeserializePackedSize()` method decodes the 3-bit size field into actual byte sizes:

| Size Pack | Byte Size |
|-----------|-----------|
| 0x00 | 1 |
| 0x10 | 2 |
| 0x20 | 4 |
| 0x30 | 12 |
| 0x40 | 16 |
| 0x50 | Read `byte` |
| 0x60 | Read `ushort` |
| 0x70 | Read `int` |

Sources: [src/Core/Classes/UDefaultProperty.cs:28-33](), [src/Core/Classes/UDefaultProperty.cs:240-271](), [src/Core/Classes/UDefaultProperty.cs:331-387]()

### UE3 Format (Version >= 120)

UE3 uses a **human-readable format** with explicit string-based type names.

| Field | Format | Description |
|-------|--------|-------------|
| Name | `UName` | Property name reference |
| Type | `string` | Property type name (e.g., "IntProperty") |
| Size | `int` | Value size in bytes |
| ArrayIndex | `int` | Static array element index |
| Type-Specific Data | Variable | E.g., struct name, enum name, bool value |
| Value | `Size` bytes | Property value data |

The type string is parsed into a `PropertyType` enum value using `Enum.Parse()`.

Sources: [src/Core/Classes/UDefaultProperty.cs:390-412](), [src/Core/Classes/UDefaultProperty.cs:510-585]()

---

## UDefaultProperty Class

The `UDefaultProperty` class encapsulates a single property tag's deserialization and decompilation.

```mermaid
classDiagram
    class UDefaultProperty {
        -UObject _Container
        -UStruct _Outer
        -UObjectStream _Buffer
        +UName Name
        +PropertyType Type
        +int Size
        +int ArrayIndex
        +bool? BoolValue
        +Deserialize() bool
        +DeserializeValue() string
        +Decompile() string
    }
    
    class PropertyType {
        <<enumeration>>
        None
        ByteProperty
        IntProperty
        BoolProperty
        FloatProperty
        ObjectProperty
        NameProperty
        StrProperty
        DelegateProperty
        ClassProperty
        ArrayProperty
        StructProperty
    }
    
    class UObject {
        +LoadBuffer() UObjectStream
        +Record(string, object)
    }
    
    class UStruct {
        +EnumerateSuper()
        +EnumerateFields()
    }
    
    UDefaultProperty --> PropertyType
    UDefaultProperty --> UObject
    UDefaultProperty --> UStruct
```

**Diagram**: UDefaultProperty class relationships

**Key Members**:

| Member | Type | Description |
|--------|------|-------------|
| `_Container` | `UObject` | The object that owns these properties |
| `_Outer` | `UStruct` | The class/struct defining the property schema |
| `_Buffer` | `UObjectStream` | Binary stream positioned at property data |
| `Name` | `UName` | Property identifier |
| `Type` | `PropertyType` | Property type discriminator |
| `Size` | `int` | Value size in bytes |
| `ArrayIndex` | `int` | Static array element index (0-based, or -1) |
| `BoolValue` | `bool?` | Boolean value (for UE3 `BoolProperty`) |

Sources: [src/Core/Classes/UDefaultProperty.cs:18-238]()

---

## Deserialization Process

### Tag Deserialization

The `Deserialize()` method reads a single property tag from the buffer and advances past its value:

```mermaid
flowchart TD
    Start["Deserialize()"] --> RecordPos["Record tag position"]
    RecordPos --> DeserTag["DeserializeNextTag()"]
    
    DeserTag --> VersionCheck{Version < 120?}
    VersionCheck -->|Yes| UE1["DeserializeTagUE1()"]
    VersionCheck -->|No| UE3["DeserializeTagUE3()"]
    
    UE1 --> ReadName1["Read Name"]
    ReadName1 --> CheckNone1{Name == None?}
    CheckNone1 -->|Yes| ReturnTrue["return true<br/>(last tag)"]
    CheckNone1 -->|No| ReadInfo["Read Info byte"]
    ReadInfo --> ParseInfo["Extract Type,<br/>Size, ArrayFlag"]
    ParseInfo --> ReadTypeData1["Read type-specific<br/>data if needed"]
    ReadTypeData1 --> ReturnFalse1["return false<br/>(more tags)"]
    
    UE3 --> ReadName2["Read Name"]
    ReadName2 --> CheckNone2{Name == None?}
    CheckNone2 -->|Yes| ReturnTrue
    CheckNone2 -->|No| ReadType["Read Type string"]
    ReadType --> ParseType["Parse to<br/>PropertyType"]
    ParseType --> ReadSize["Read Size"]
    ReadSize --> ReadArrayIdx["Read ArrayIndex"]
    ReadArrayIdx --> ReadTypeData2["DeserializeTypeDataUE3()"]
    ReadTypeData2 --> ReturnFalse2["return false<br/>(more tags)"]
    
    ReturnFalse1 --> RecordValue["Record value position"]
    ReturnFalse2 --> RecordValue
    RecordValue --> Skip["Skip Size bytes"]
    Skip --> End["return true"]
    ReturnTrue --> End
```

**Diagram**: Tag deserialization control flow

The method returns `false` if there are more tags to read, or `true` if the terminating "None" tag was encountered.

Sources: [src/Core/Classes/UDefaultProperty.cs:298-328]()

### Value Deserialization

Value deserialization is deferred until needed (lazy loading). The `DeserializeValue()` method seeks back to the recorded value position and dispatches to type-specific logic:

```mermaid
flowchart TD
    Start["DeserializeValue()"] --> Seek["Seek to value position"]
    Seek --> Switch["Switch on Type"]
    
    Switch --> Bool["BoolProperty"]
    Switch --> Int["IntProperty"]
    Switch --> Float["FloatProperty"]
    Switch --> Str["StrProperty"]
    Switch --> Name["NameProperty"]
    Switch --> Obj["ObjectProperty"]
    Switch --> Struct["StructProperty"]
    Switch --> Array["ArrayProperty"]
    Switch --> Byte["ByteProperty"]
    Switch --> Delegate["DelegateProperty"]
    
    Bool --> BoolLogic["Read byte or<br/>use BoolValue"]
    Int --> ReadInt["Read int32"]
    Float --> ReadFloat["Read float"]
    Str --> ReadString["Read string"]
    Name --> ReadName["Read UName"]
    Obj --> ReadObj["Read UObject<br/>+ inline logic"]
    Struct --> StructLogic["Atomic or<br/>tagged struct"]
    Array --> ArrayLogic["Read count +<br/>recursive deserialize"]
    Byte --> ByteLogic["Read enum name<br/>or byte value"]
    Delegate --> DelegateLogic["Read object<br/>+ function name"]
    
    BoolLogic --> Format["Format as<br/>string"]
    ReadInt --> Format
    ReadFloat --> Format
    ReadString --> Format
    ReadName --> Format
    ReadObj --> Format
    StructLogic --> Format
    ArrayLogic --> Format
    ByteLogic --> Format
    DelegateLogic --> Format
    
    Format --> Return["return string"]
```

**Diagram**: Value deserialization dispatch

Sources: [src/Core/Classes/UDefaultProperty.cs:593-603](), [src/Core/Classes/UDefaultProperty.cs:605-1452]()

---

## Property Type Handlers

The `LegacyDeserializeDefaultPropertyValue()` method contains a massive switch statement handling each property type. Below are the major categories:

### Primitive Types

| PropertyType | Deserialization Logic | Output Format |
|--------------|----------------------|---------------|
| `BoolProperty` | Read `byte` (or use `BoolValue`) | `"true"` or `"false"` |
| `IntProperty` | Read `int32` | Decimal integer |
| `FloatProperty` | Read `float32` | Decimal float |
| `ByteProperty` | Read `byte` or enum name | Decimal or `EnumName.Value` |
| `StrProperty` | Read length-prefixed string | Quoted string literal |
| `NameProperty` | Read `UName` reference | Quoted name |

Sources: [src/Core/Classes/UDefaultProperty.cs:644-764]()

### Reference Types

```mermaid
graph TB
    subgraph "ObjectProperty/ComponentProperty"
        ReadRef["Read UObject<br/>reference"]
        CheckNull{Object == null?}
        CheckInline{Should inline?}
        InlineObj["Decompile object<br/>inline (T3D)"]
        RefObj["Format reference<br/>path"]
        
        ReadRef --> CheckNull
        CheckNull -->|Yes| None["'none'"]
        CheckNull -->|No| CheckInline
        CheckInline -->|Yes| InlineObj
        CheckInline -->|No| RefObj
    end
    
    subgraph "DelegateProperty"
        ReadOwner["Read function<br/>owner object"]
        ReadFunc["Read function<br/>name"]
        CombineDelegate["Format as<br/>Owner.Function"]
        
        ReadOwner --> ReadFunc
        ReadFunc --> CombineDelegate
    end
    
    subgraph "ClassProperty"
        ReadClass["Read UClass<br/>reference"]
        FormatClass["Format as<br/>Class'Path'"]
        
        ReadClass --> FormatClass
    end
```

**Diagram**: Reference type deserialization patterns

**Object Inlining**: If the referenced object's `Outer` is the current container and it hasn't been inlined yet, the object is decompiled in-place using T3D "begin object" syntax. This is tracked via `UDecompilingState.s_inlinedSubObjects`.

Sources: [src/Core/Classes/UDefaultProperty.cs:766-865]()

### Struct Types

Structs can be serialized in two ways:

1. **Atomic/Immutable Structs** - Serialized using a fixed binary layout (e.g., `Vector`, `Rotator`, `Color`)
2. **Tagged Structs** - Serialized as nested property tags

```mermaid
flowchart TD
    Start["StructProperty"] --> FindProp["Find property<br/>definition"]
    FindProp --> CheckBinary{Can serialize<br/>as binary?}
    
    CheckBinary -->|Yes| ParseName["Parse StructName"]
    ParseName --> CheckImmutable{Is immutable<br/>struct?}
    CheckImmutable -->|Yes| Atomic["Deserialize atomic<br/>(Vector/Rotator/etc)"]
    CheckImmutable -->|No| Tagged["Deserialize as tags"]
    
    CheckBinary -->|No| Tagged
    
    Atomic --> Return["return '(X,Y,Z)'"]
    Tagged --> Loop["Loop: read nested tags"]
    Loop --> RecurseValue["Recursive<br/>DeserializeValue()"]
    RecurseValue --> CheckMore{More tags?}
    CheckMore -->|Yes| Loop
    CheckMore -->|No| Return2["return '(a=1,b=2)'"]
```

**Diagram**: Struct deserialization logic

**Atomic structs** include:
- `Vector` (12 bytes: 3 floats)
- `Rotator` (12 bytes: 3 ints)
- `Color` (4 bytes: 4 bytes)
- `LinearColor` (16 bytes: 4 floats)
- `Guid` (16 bytes: 4 ints)
- `Plane` (16 bytes: 4 floats)
- `Box`, `Quat`, `Matrix`, `TwoVectors`, etc.

Sources: [src/Core/Classes/UDefaultProperty.cs:867-925](), [src/Core/Classes/Props/UStructProperty.cs:1-450]()

### Array Types

Dynamic arrays are serialized as:
1. Element count (compact index)
2. Sequence of element values

```mermaid
flowchart TD
    Start["ArrayProperty"] --> ReadCount["Read array count"]
    ReadCount --> CheckZero{Count == 0?}
    CheckZero -->|Yes| None["return 'none'"]
    
    CheckZero -->|No| FindProp["Find array property<br/>definition"]
    FindProp --> GetInnerType["Get inner<br/>property type"]
    GetInnerType --> Loop["For each element"]
    
    Loop --> RecurseValue["Recursive<br/>DeserializeValue()"]
    RecurseValue --> Append["Append to output"]
    Append --> CheckMore{More elements?}
    CheckMore -->|Yes| Loop
    CheckMore -->|No| Return["return '(elem1,elem2)'"]
```

**Diagram**: Array deserialization

The inner type is determined by:
1. `InnerTypeName` field (UE4/DNF only)
2. Associated `UArrayProperty` definition
3. Fallback to `UnrealConfig.VariableTypes` table

Sources: [src/Core/Classes/UDefaultProperty.cs:927-1069]()

---

## Version-Specific Handling

### UE1 Differences

- **Packed tag format** with bit fields
- **No type strings** - type is a 4-bit integer
- **Variable-length ArrayIndex** encoding
- `BoolProperty` value stored in Info byte bit

### UE2 Changes

- Introduced string-based type names (version 120+)
- Added `DelegateProperty` type
- Expanded property flags

### UE3 Changes

- **Enum tag names** for `ByteProperty` (version 175+)
- **Bool as byte** in tag metadata (version 584+)
- **Struct names** in tag for `StructProperty`
- **Fast serialization** for immutable structs (version 220+)

### Game-Specific Formats

Some games use non-standard tag formats:

**Batman (Arkham series)**: Uses offset-based tags instead of name references for certain properties. Property names are replaced with memory offsets, and types use custom integer mappings.

Sources: [src/Core/Classes/UDefaultProperty.cs:413-509]()

**Borderlands**: Custom property types like `ByteAttributeProperty`, `FloatAttributeProperty`

Sources: [src/UnrealTypes.cs:38-42]()

---

## Property Lookup

When deserializing struct and array values, the system needs to find the associated `UProperty` definition to determine the inner type. The `FindProperty<T>()` method walks the inheritance chain:

```mermaid
flowchart TD
    Start["FindProperty()"] --> Loop["For each super class"]
    Loop --> Fields["Enumerate fields"]
    Fields --> Match{Name matches?}
    Match -->|No| NextField["Next field"]
    Match -->|Yes| CheckType{Type matches?}
    
    CheckType -->|No| NextField
    CheckType -->|Yes| Special{Special handling?}
    
    Special -->|StructProperty| SetStruct["Set outer to<br/>Struct definition"]
    Special -->|ArrayProperty| SetInner["Set outer to<br/>InnerProperty.Struct"]
    Special -->|Other| Return["return property"]
    
    SetStruct --> Return
    SetInner --> Return
    NextField --> Fields
    Loop --> NextSuper{More supers?}
    NextSuper -->|Yes| Loop
    NextSuper -->|No| ReturnNull["return null"]
```

**Diagram**: Property lookup algorithm

This is critical for nested structs and arrays where the schema must be known to correctly deserialize values.

Sources: [src/Core/Classes/UDefaultProperty.cs:111-161]()

---

## Decompilation Output

The `Decompile()` method converts a property tag into UnrealScript default property syntax:

```
PropertyName=Value                    // Simple assignment
PropertyName[3]=Value                 // Static array element
__MyDelegate__Delegate=Obj.Function   // Normalized delegate name
```

For inlined sub-objects:

```
begin object name="MyComponent" class=StaticMeshComponent
    StaticMesh=StaticMesh'Package.Mesh'
end object
Components(0)=MyComponent
```

The output format follows Unreal's T3D (Text 3D) conventions, with special handling for:
- Quoted string literals with escape sequences
- Enum qualified names (`EEnumType.VALUE`)
- Object reference paths (`Class'Package.Object'`)
- Struct tuple syntax (`(X=1.0,Y=2.0,Z=3.0)`)

Sources: [src/Core/Classes/UDefaultProperty.cs:66-109](), [src/UnrealScript/PropertyDisplay.cs:1-400]()

---

## Binary Metadata Recording

When `BINARYMETADATA` is defined, each deserialized field is recorded using the `Record()` method. This builds a log of all read operations with their positions and values, used for debugging and the "View Buffer" feature.

```mermaid
graph LR
    Deserialize["Deserialize()"] --> Read["Read value<br/>at position X"]
    Read --> Record["Record(name, value)"]
    Record --> BinaryMetaData["BinaryMetaData.Fields"]
    BinaryMetaData --> Display["Display in<br/>UE Explorer"]
```

**Diagram**: Binary metadata collection flow

Sources: [src/Core/Classes/UDefaultProperty.cs:163-170](), [src/BinaryMetaData.cs:1-87]()

---

## Summary

Property deserialization is a version-aware system that reads property tags and values from binary data:

1. **Tag formats** evolved from packed UE1 to string-based UE3
2. **UDefaultProperty** encapsulates tag metadata and value deserialization
3. **Type-specific handlers** convert binary values to UnrealScript syntax
4. **Property lookup** resolves schema for nested structures
5. **Object inlining** supports T3D sub-object declarations

The system must handle dozens of property types, multiple engine versions, and game-specific extensions while maintaining compatibility across 17+ years of engine evolution.

Sources: [src/Core/Classes/UDefaultProperty.cs:1-1452](), [src/UnrealTypes.cs:1-65](), [src/UnrealFlags.cs:1-1500]()

---

# Page: Bytecode Deserialization

# Bytecode Deserialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



Bytecode deserialization is the process of reading and parsing the compiled UnrealScript bytecode from package files into structured token objects. This page describes the binary format of bytecode streams, the token structure, and the deserialization mechanisms that transform raw bytes into a sequence of typed token objects.

For information about how these tokens are decompiled back into UnrealScript source code, see [Bytecode Token System](#4.4). For the stream primitives used to read binary data, see [Stream System](#3.1).

## Bytecode Storage in Packages

Bytecode is stored within `UStruct` objects (and their derivatives: `UFunction`, `UState`, `UClass`) as a contiguous byte array. The bytecode region begins at `ScriptOffset` and spans `ByteScriptSize` bytes (or `DataScriptSize` in newer package versions).

**Storage Layout:**

```mermaid
graph LR
    UStruct["UStruct Object"] --> ScriptOffset["ScriptOffset<br/>(file position)"]
    UStruct --> ByteScriptSize["ByteScriptSize<br/>(total bytes)"]
    UStruct --> DataScriptSize["DataScriptSize<br/>(code bytes, UE3+)"]
    
    ScriptOffset --> ByteStream["Bytecode Stream"]
    ByteStream --> Token1["Token 1<br/>OpCode + Data"]
    Token1 --> Token2["Token 2<br/>OpCode + Data"]
    Token2 --> TokenN["Token N<br/>OpCode + Data"]
    
    ByteScriptSize -.->|"limits"| TokenN
```

**Sources:** [src/Core/Classes/UStruct.cs:323-366]()

The `UStruct` class maintains the bytecode buffer:

| Field | Type | Purpose |
|-------|------|---------|
| `ScriptOffset` | `long` | Absolute file position where bytecode begins |
| `ScriptSize` | `int` | Actual size read (may differ from `ByteScriptSize`) |
| `ByteScriptSize` | `int` | Serialized bytecode size in bytes (UE1/UE2) |
| `DataScriptSize` | `int` | Code-only size, excluding data (UE3+, version ≥ 322) |
| `ByteCodeManager` | `UByteCodeDecompiler` | The deserializer instance |

In UE3+ (package version ≥ 322), `DataScriptSize` represents the size of executable code tokens only, while `ByteScriptSize` includes additional data. For older packages, these values are identical.

**Sources:** [src/Core/Classes/UStruct.cs:22-70]()

## Token Structure

Each bytecode token consists of an opcode byte followed by opcode-specific data. Tokens can contain references to package objects, nested tokens, or primitive values.

### Token Base Class

```mermaid
graph TB
    Token["Token (Abstract)"]
    Token --> OpCode["OpCode: byte<br/>(The raw bytecode opcode)"]
    Token --> Position["Position: int<br/>(Memory offset from ScriptOffset)"]
    Token --> Size["Size: short<br/>(Total memory size including children)"]
    Token --> StoragePosition["StoragePosition: int<br/>(File offset from ScriptOffset)"]
    Token --> StorageSize["StorageSize: short<br/>(File size including children)"]
    Token --> Decompiler["Decompiler: UByteCodeDecompiler<br/>(Reference to deserializer)"]
    
    Token --> Methods["Methods"]
    Methods --> Deserialize["Deserialize(stream)<br/>(Read token-specific data)"]
    Methods --> PostDeserialized["PostDeserialized()<br/>(Post-processing hook)"]
```

**Sources:** [src/Core/Tokens/Token.cs:13-45]()

The `Token` base class defines the structure for all bytecode tokens:

- **`OpCode`**: The raw byte value read from the stream (e.g., `0x04` for `LocalVariable` in UE2)
- **`Position`**: Token's position in memory relative to `ScriptOffset`, used for control flow analysis
- **`Size`**: Total memory footprint including child tokens, used for VM memory layout
- **`StoragePosition`**: Token's file position relative to `ScriptOffset`
- **`StorageSize`**: Total file size including child tokens

The distinction between memory size (`Position`/`Size`) and storage size (`StoragePosition`/`StorageSize`) is critical: memory size reflects the VM's in-memory layout (with alignment padding), while storage size reflects the on-disk layout.

**Sources:** [src/Core/Tokens/Token.cs:19-36]()

## The Deserialization Process

Bytecode deserialization is performed by the `UByteCodeDecompiler` class, which is instantiated when a `UStruct` loads its script data.

### Deserialization Flow

```mermaid
graph TB
    Start["UStruct.Deserialize()"] --> CheckSize{"ByteScriptSize > 0?"}
    CheckSize -->|No| End["No bytecode"]
    CheckSize -->|Yes| CreateMgr["Create UByteCodeDecompiler"]
    
    CreateMgr --> SetupSizes["SetupMemorySizes()<br/>Configure _NameMemorySize<br/>Configure _ObjectMemorySize"]
    
    SetupSizes --> InitDeser["Deserialize() called"]
    InitDeser --> InitState["Initialize state:<br/>ScriptPosition = 0<br/>DeserializedTokens = []<br/>_Labels = []"]
    
    InitState --> LoadBuf["LoadBuffer()<br/>Seek to ScriptOffset"]
    
    LoadBuf --> Loop{"ScriptPosition<br/>< ScriptSize?"}
    Loop -->|Yes| ReadOpCode["ReadByte() → opcode<br/>AlignSize(1)"]
    
    ReadOpCode --> CheckNative{"opcode < ExtendedNative?"}
    CheckNative -->|Yes| CreateToken["TokenFactory.CreateToken(opcode)"]
    CheckNative -->|No| CheckFirst{"opcode >= FirstNative?"}
    
    CheckFirst -->|Yes| CreateNative["TokenFactory.CreateNativeToken(opcode)"]
    CheckFirst -->|No| ReadExt["ReadByte() → extension<br/>AlignSize(1)"]
    
    ReadExt --> CreateExtNative["nativeIndex = (opcode-ExtendedNative)<<8 | extension<br/>TokenFactory.CreateNativeToken(nativeIndex)"]
    
    CreateToken --> TokenDeser["token.Deserialize(stream)"]
    CreateNative --> TokenDeser
    CreateExtNative --> TokenDeser
    
    TokenDeser --> UpdateToken["token.Position = scriptPosition<br/>token.StoragePosition = filePosition-1<br/>token.Size = new - old position"]
    
    UpdateToken --> PostDeser["token.PostDeserialized()"]
    PostDeser --> AddToken["DeserializedTokens.Add(token)"]
    
    AddToken --> Loop
    Loop -->|No| Complete["Deserialization complete"]
    Complete --> End
```

**Sources:** [src/ByteCodeDecompiler.cs:118-164](), [src/ByteCodeDecompiler.cs:201-236]()

### Key Deserialization Methods

The deserialization process centers around these methods in `UByteCodeDecompiler`:

**`Deserialize()`** [src/ByteCodeDecompiler.cs:118-164]()
- Main entry point for bytecode deserialization
- Initializes tracking state (`ScriptPosition`, `DeserializedTokens`, `_Labels`)
- Loops until all bytes in the script buffer are consumed
- Handles exceptions gracefully (stack overflow, end of stream)

**`DeserializeNext()`** [src/ByteCodeDecompiler.cs:220-236]()
- Reads one complete token from the stream
- Calls `DeserializeNextOpCodeToToken()` to determine token type
- Updates token metadata (`Position`, `Size`, `StoragePosition`, `StorageSize`)
- Invokes `token.Deserialize(stream)` for token-specific data
- Calls `token.PostDeserialized()` for post-processing

**`DeserializeNextOpCodeToToken()`** [src/ByteCodeDecompiler.cs:201-218]()
- Reads opcode byte and determines token type via `TokenFactory`
- Handles extended native indices (two-byte opcodes for large native function tables)
- Returns an instantiated token object ready for deserialization

### Token-Specific Deserialization

Each token type implements its own `Deserialize(IUnrealStream stream)` method to read its specific data. Tokens can recursively deserialize child tokens.

**Example: JumpToken** [src/Core/Tokens/JumpTokens.cs:82-114]()

```mermaid
graph LR
    JumpToken["JumpToken.Deserialize()"] --> ReadOffset{"Version >= UE4?"}
    ReadOffset -->|Yes| ReadInt32["ReadInt32() → CodeOffset<br/>AlignSize(4)"]
    ReadOffset -->|No| ReadUInt16["ReadUInt16() → CodeOffset<br/>AlignSize(2)"]
    
    ReadInt32 --> PostDeser["PostDeserialized()<br/>Register label"]
    ReadUInt16 --> PostDeser
```

**Example: FinalFunctionToken** [src/Core/Tokens/FunctionTokens.cs:165-177]()

```mermaid
graph LR
    FinalFunc["FinalFunctionToken.Deserialize()"] --> ReadFunc["ReadObject<UFunction>()<br/>AlignObjectSize()"]
    ReadFunc --> DeserCall["DeserializeCall()"]
    DeserCall --> DeserParms["DeserializeParms()"]
    DeserParms --> Loop{"Next token"}
    Loop -->|Not EndFunctionParms| DeserNext["DeserializeNext()"]
    DeserNext --> Loop
    Loop -->|EndFunctionParms| DebugToken["DeserializeDebugToken()"]
```

**Sources:** [src/Core/Tokens/JumpTokens.cs:82-114](), [src/Core/Tokens/FunctionTokens.cs:165-177](), [src/Core/Tokens/FunctionTokens.cs:20-40]()

## Memory Alignment and Size Tracking

The VM requires proper memory alignment for different data types. `UByteCodeDecompiler` tracks both the file position (storage) and memory position (runtime layout) separately.

### Memory Size Configuration

```mermaid
graph TB
    Setup["SetupMemorySizes()"] --> CheckBioShock{"Build == BioShock?"}
    CheckBioShock -->|Yes| NameSize8["_NameMemorySize = 8<br/>(int Index + int Number)"]
    CheckBioShock -->|No| CheckVersion{"Version >= 343?"}
    
    CheckVersion -->|Yes| NameSize8
    CheckVersion -->|No| NameSize4["_NameMemorySize = 4<br/>(int Index only)"]
    
    NameSize8 --> CheckObjVersion{"Version >= 587<br/>|| Build == GoWUE?"}
    NameSize4 --> CheckObjVersion
    
    CheckObjVersion -->|Yes| ObjSize8["_ObjectMemorySize = 8<br/>(64-bit pointer)"]
    CheckObjVersion -->|No| ObjSize4["_ObjectMemorySize = 4<br/>(32-bit pointer)"]
```

**Sources:** [src/ByteCodeDecompiler.cs:72-96]()

The memory sizes vary by package version:

| Version | Name Size | Object Size | Notes |
|---------|-----------|-------------|-------|
| < 343 | 4 bytes | 4 bytes | Name index only, 32-bit pointers |
| ≥ 343 | 8 bytes | 4 bytes | Name index + number, 32-bit pointers |
| ≥ 587 | 8 bytes | 8 bytes | Name index + number, 64-bit pointers |
| BioShock (any) | 8 bytes | 4 bytes | Special case: early 8-byte names |

### Alignment Methods

The decompiler provides alignment methods to update `ScriptPosition`:

- **`AlignSize(int size)`** [src/ByteCodeDecompiler.cs:99-102]() - Advances position by arbitrary byte count
- **`AlignNameSize()`** [src/ByteCodeDecompiler.cs:105-108]() - Advances by `_NameMemorySize`
- **`AlignObjectSize()`** [src/ByteCodeDecompiler.cs:110-114]() - Advances by `_ObjectMemorySize`

Tokens call these methods after reading data to maintain correct memory position tracking. The `ScriptPosition` is used to determine token positions for control flow analysis (jumps, labels, nesting).

**Sources:** [src/ByteCodeDecompiler.cs:98-114]()

### Example: Reading a Name Reference

```mermaid
graph LR
    Token["Token.ReadName(stream)"] --> CheckBatman{"Build == Batman4?"}
    CheckBatman -->|Yes| ReadIndex["ReadInt32() → nameIndex<br/>AlignSize(4)"]
    CheckBatman -->|No| ReadNameRef["ReadNameReference()<br/>AlignNameSize()"]
    
    ReadIndex --> Return["UName(nameIndex, 0)"]
    ReadNameRef --> Return
```

**Sources:** [src/Core/Tokens/Token.cs:120-142]()

## Token Factory and Opcode Mapping

The `TokenFactory` maps bytecode opcodes to token types. This mapping varies by engine version and game-specific branches.

### Opcode Resolution

```mermaid
graph TB
    ReadOpCode["Read OpCode Byte"] --> RangeCheck{"OpCode Range?"}
    
    RangeCheck -->|"< ExtendedNative<br/>(0x60)"| StandardToken["Standard Token<br/>GetTokenTypeFromOpCode(opCode)"]
    RangeCheck -->|">= FirstNative<br/>(0x70)"| SingleNative["Native Function Token<br/>CreateNativeToken(opCode)"]
    RangeCheck -->|"ExtendedNative to FirstNative"| ReadExtension["Read Extension Byte"]
    
    ReadExtension --> CalcIndex["nativeIndex =<br/>(opCode - ExtendedNative) << 8<br/>| extension"]
    CalcIndex --> ExtendedNative["Extended Native Token<br/>CreateNativeToken(nativeIndex)"]
    
    StandardToken --> CreateToken["TokenFactory.CreateToken()<br/>Instantiate typed token"]
    SingleNative --> CreateNative["TokenFactory.CreateNativeToken()<br/>Instantiate native token"]
    ExtendedNative --> CreateNative
```

**Sources:** [src/ByteCodeDecompiler.cs:201-218]()

The opcode space is divided into three ranges:

| Range | Purpose | Example |
|-------|---------|---------|
| 0x00 - 0x5F | Standard expression tokens | `LocalVariable(0x00)`, `Return(0x04)`, `Jump(0x06)` |
| 0x60 - 0x6F | Extended native indices | Two-byte sequence for natives ≥ 256 |
| 0x70 - 0xFF | Native function tokens | Single-byte for natives 0-255 |

**Extended Native Encoding:**

For native functions with indices ≥ 256, the engine uses a two-byte encoding:
- First byte: `ExtendedNative + (index >> 8)` (typically 0x60 to 0x6F)
- Second byte: `index & 0xFF`
- Combined: `nativeIndex = ((firstByte - 0x60) << 8) | secondByte`

This allows addressing up to 4096 native functions (0x000 to 0xFFF).

**Sources:** [src/ByteCodeDecompiler.cs:201-218]()

## Version-Specific Considerations

Bytecode format varies significantly across engine versions. The deserialization system accounts for these differences through version checks.

### Key Version Milestones

| Version | Change | Impact |
|---------|--------|--------|
| 186 | Added `ReturnExpressionAddedToReturnToken` | `ReturnToken` may include expression |
| 201 | Added `EatReturnValue` property | Function return handling changed |
| 300 | Optional parameters introduced | Functions may have default value tokens |
| 322 | `DataScriptSize` separate from `ByteScriptSize` | Code and data sizes differ |
| 343 | `NumberAddedToName` | Name references include numeric suffix |
| 512 | UE3 changes to context tokens | Property type field size changed |
| 587 | 64-bit object pointers | Object reference size doubled |

**Sources:** [src/ByteCodeDecompiler.cs:72-96](), [src/Core/Tokens/OtherTokens.cs:169-183](), [src/Core/Tokens/ContextTokens.cs:44-58]()

### Game-Specific Token Remapping

Some games modify the token map. The `EngineBranch` system (see [Engine Branches](#5.2)) handles these variations:

**Example: Batman 4 Name References**

Batman: Arkham Knight (Batman4) reduces name references in tokens to 4-byte indices instead of the standard 8-byte format (index + number). The `Token.ReadName()` method checks for this:

```
if (Package.Build == Batman4)
    return ReadNameNoNumber(stream);  // 4 bytes
else
    return ReadNameReference(stream);  // 8 bytes
```

**Sources:** [src/Core/Tokens/Token.cs:120-142]()

## DebugInfo Tokens

The engine inserts `DebugInfoToken` markers throughout bytecode to track source line numbers and execution context. These tokens are skipped during normal token traversal but preserved for debugging.

### DebugInfo Structure

```mermaid
graph LR
    DebugInfo["DebugInfoToken"] --> Version["Version: int<br/>(usually 100)"]
    DebugInfo --> Line["Line: int<br/>(source line number)"]
    DebugInfo --> TextPos["TextPos: int<br/>(character offset)"]
    DebugInfo --> OpCode["OpCode: DebugInfo enum<br/>(execution context)"]
```

**Sources:** [src/Core/Tokens/OtherTokens.cs:314-361]()

### DebugInfo OpCodes

The `DebugInfo` enum indicates the execution context:

| OpCode | Context |
|--------|---------|
| `PrevStack` | Returning from function call |
| `PrevStackLatent` | Returning from latent function |
| `NewStack` | Entering function call |

Some older packages (Unreal2, Lead engine) serialize the opcode as a null-terminated ASCII string instead of a byte enum.

**Sources:** [src/Core/Tokens/OtherTokens.cs:314-361]()

### DebugInfo Detection

The deserializer may encounter `DebugInfo` tokens in two ways:

1. **Explicit**: Read as part of normal token stream
2. **Implicit**: Detected after certain tokens (e.g., `FinalFunctionToken`)

The `DeserializeDebugToken()` method [src/ByteCodeDecompiler.cs:166-199]() attempts to peek ahead and deserialize a `DebugInfo` token if present, verifying it's valid by checking the version field equals 100.

**Sources:** [src/ByteCodeDecompiler.cs:166-199]()

## Deserialized Token Collection

After deserialization completes, the `DeserializedTokens` list contains all tokens in stream order. This list is used during decompilation and control flow analysis.

### Token Navigation

The decompiler maintains a `CurrentTokenIndex` to traverse the token list:

```mermaid
graph LR
    DeserTokens["DeserializedTokens: List<Token>"] --> CurrentIdx["CurrentTokenIndex: int<br/>(Current position in list)"]
    
    CurrentIdx --> NextToken["NextToken<br/>(++index, return token)"]
    CurrentIdx --> PeekToken["PeekToken<br/>(return token[index+1])"]
    CurrentIdx --> PrevToken["PreviousToken<br/>(return token[index-1])"]
    CurrentIdx --> CurrentToken["CurrentToken<br/>(return token[index])"]
```

**Sources:** [src/ByteCodeDecompiler.cs:29-40]()

These accessors enable tokens to query surrounding tokens during deserialization or decompilation. For example, a `JumpToken` can look ahead to determine if it's part of a switch statement.

### Label Registration

During deserialization, certain tokens (e.g., `JumpToken`, `GotoLabelToken`) register labels via `PostDeserialized()`. These labels are stored in the `_Labels` list for use during decompilation.

```mermaid
graph TB
    Jump["JumpToken.PostDeserialized()"] --> CreateLabel["Create ULabelEntry"]
    CreateLabel --> SetName["Name = OffsetLabelName(CodeOffset)"]
    CreateLabel --> SetPos["Position = CodeOffset"]
    SetName --> AddLabel["Add to _Labels list"]
    SetPos --> AddLabel
```

**Sources:** [src/ByteCodeDecompiler.cs:103-114]() (in JumpToken)

Labels allow the decompiler to generate named targets for jump statements and reconstruct control flow structures.

---

**Page Summary:**

Bytecode deserialization converts the raw bytecode stream stored in `UStruct` objects into a structured sequence of typed `Token` objects. The `UByteCodeDecompiler` class orchestrates this process by:

1. Reading opcodes and instantiating appropriate token types via `TokenFactory`
2. Tracking both memory layout (for VM) and storage layout (for file I/O)
3. Handling version-specific formats and game-specific variations
4. Building a navigable token list for subsequent decompilation

This deserialized representation serves as the foundation for the decompilation system described in [Bytecode Token System](#4.4).

---

# Page: Decompilation System

# Decompilation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



## Purpose and Scope

The Decompilation System transforms deserialized binary bytecode and object metadata into human-readable UnrealScript source code. This includes reconstructing class declarations, function signatures, property declarations, control flow statements, and expressions from their compiled binary representations.

For information about the binary deserialization process that precedes decompilation, see [Deserialization System](#3). For details on the build-specific customizations that affect decompilation output, see [Game-Specific Support](#5).

---

## Architecture Overview

The decompilation system operates on two parallel tracks: **bytecode decompilation** and **object structure decompilation**.

### Component Architecture

```mermaid
graph TB
    subgraph "Input Layer"
        Deserialized["DeserializedTokens<br/>(List&lt;Token&gt;)"]
        Objects["Loaded UObjects<br/>(UClass, UFunction, UProperty, etc.)"]
    end
    
    subgraph "Bytecode Track"
        ByteCodeMgr["UByteCodeDecompiler<br/>src/ByteCodeDecompiler.cs"]
        TokenFactory["TokenFactory<br/>Opcode → Token mapping"]
        NestMgr["NestManager<br/>Control flow reconstruction"]
        
        ByteCodeMgr --> TokenFactory
        ByteCodeMgr --> NestMgr
    end
    
    subgraph "Object Track"
        ClassDecomp["UClass.Decompile()<br/>src/Core/Classes/UClassDecompiler.cs"]
        FunctionDecomp["UFunction.Decompile()<br/>src/Core/Classes/UFunctionDecompiler.cs"]
        PropertyDecomp["UProperty.Decompile()<br/>src/Core/Classes/Props/UPropertyDecompiler.cs"]
        
        ClassDecomp --> FunctionDecomp
        ClassDecomp --> PropertyDecomp
    end
    
    subgraph "Output Layer"
        UnrealScript["UnrealScript Source<br/>.uc files"]
    end
    
    Deserialized --> ByteCodeMgr
    Objects --> ClassDecomp
    
    ByteCodeMgr --> UnrealScript
    ClassDecomp --> UnrealScript
    FunctionDecomp --> ByteCodeMgr
```

**Key Components:**

| Component | File Path | Responsibility |
|-----------|-----------|----------------|
| `UByteCodeDecompiler` | [src/ByteCodeDecompiler.cs:19-1000]() | Core bytecode token processor and decompilation orchestrator |
| `TokenFactory` | [src/Branch/EngineBranch.cs]() | Maps opcodes to token types based on build configuration |
| `NestManager` | [src/ByteCodeDecompiler.cs:243-351]() | Reconstructs control flow structures (if/else, loops, switch) |
| `UClass.Decompile()` | [src/Core/Classes/UClassDecompiler.cs:66-79]() | Generates class declarations and structure |
| `UFunction.Decompile()` | [src/Core/Classes/UFunctionDecompiler.cs:22-30]() | Generates function signatures and code |
| `UProperty.Decompile()` | [src/Core/Classes/Props/UPropertyDecompiler.cs:19-26]() | Generates property declarations with flags |

Sources: [src/ByteCodeDecompiler.cs:1-1000](), [src/Core/Classes/UClassDecompiler.cs:1-621](), [src/Core/Classes/UFunctionDecompiler.cs:1-366](), [src/Core/Classes/Props/UPropertyDecompiler.cs:1-574]()

---

## Token System

Tokens represent individual bytecode operations and expressions. Each token type implements deserialization and decompilation logic specific to its operation.

### Token Type Hierarchy

```mermaid
graph TB
    Token["Token (abstract)<br/>src/Core/Tokens/Token.cs:13"]
    
    Token --> FieldToken["FieldToken<br/>Variable references"]
    Token --> FunctionToken["FunctionToken<br/>Function calls"]
    Token --> JumpToken["JumpToken<br/>Control flow"]
    Token --> CastToken["CastToken<br/>Type conversions"]
    Token --> ContextToken["ContextToken<br/>Member access"]
    Token --> OtherToken["Other Tokens<br/>Literals, operators, etc."]
    
    FieldToken --> InstanceVarTok["InstanceVariableToken"]
    FieldToken --> LocalVarTok["LocalVariableToken"]
    FieldToken --> DefaultVarTok["DefaultVariableToken"]
    
    FunctionToken --> FinalFuncTok["FinalFunctionToken"]
    FunctionToken --> VirtualFuncTok["VirtualFunctionToken"]
    FunctionToken --> NativeFuncTok["NativeFunctionToken"]
    
    JumpToken --> JumpIfNotTok["JumpIfNotToken"]
    JumpToken --> ReturnTok["ReturnToken"]
    
    CastToken --> PrimitiveCastTok["PrimitiveCastToken"]
    CastToken --> DynamicCastTok["DynamicCastToken"]
    
    ContextToken --> ClassContextTok["ClassContextToken"]
    ContextToken --> StructMemberTok["StructMemberToken"]
```

### Token Base Class

The `Token` base class provides core functionality for all token types:

| Member | Type | Purpose |
|--------|------|---------|
| `OpCode` | `byte` | Raw serialized byte-code value |
| `Position` | `int` | Position in memory relative to `ScriptOffset` |
| `Size` | `short` | Size in memory, inclusive of child tokens |
| `Deserialize()` | `virtual` | Reads token-specific data from stream |
| `Decompile()` | `virtual` | Generates UnrealScript source text |
| `DeserializeNext()` | `protected` | Deserializes the next token in sequence |
| `DecompileNext()` | `protected` | Decompiles the next token in sequence |

Sources: [src/Core/Tokens/Token.cs:13-180]()

### Token Categories

**Field Tokens** ([src/Core/Tokens/FieldTokens.cs:10-149]())
- `InstanceVariableToken` - References to class properties (`this.Field`)
- `LocalVariableToken` - References to function-local variables
- `DefaultVariableToken` - References to default property values (`default.Field`)
- `StateVariableToken` - References to state-local variables

**Function Tokens** ([src/Core/Tokens/FunctionTokens.cs:20-349]())
- `FinalFunctionToken` - Calls to final/non-virtual functions
- `VirtualFunctionToken` - Calls to virtual functions
- `GlobalFunctionToken` - Calls to global functions (`global.Func()`)
- `NativeFunctionToken` - Calls to native/intrinsic functions

**Jump Tokens** ([src/Core/Tokens/JumpTokens.cs:13-697]())
- `JumpToken` - Unconditional jumps (`goto`, `break`, implicit control flow)
- `JumpIfNotToken` - Conditional jumps (`if`, `while`, `do-until`)
- `ReturnToken` - Function returns with optional expression
- `SwitchToken` - Switch statement with case expressions

**Cast Tokens** ([src/Core/Tokens/CastTokens.cs:15-334]())
- `PrimitiveCastToken` - Primitive type conversions (`int()`, `float()`, etc.)
- `DynamicCastToken` - Dynamic class casts (`Class(expr)`)
- `MetaCastToken` - Meta-class casts (`<Class>(expr)`)
- `InterfaceCastToken` - Interface type casts

**Context Tokens** ([src/Core/Tokens/ContextTokens.cs:13-172]())
- `ContextToken` - Member access (`obj.field`)
- `ClassContextToken` - Static member access (`Class'Pkg.Class'.static.Func()`)
- `InterfaceContextToken` - Interface member access
- `StructMemberToken` - Struct member access with copy/modification flags

Sources: [src/Core/Tokens/FieldTokens.cs:1-151](), [src/Core/Tokens/FunctionTokens.cs:1-353](), [src/Core/Tokens/JumpTokens.cs:1-697](), [src/Core/Tokens/CastTokens.cs:1-334](), [src/Core/Tokens/ContextTokens.cs:1-174]()

---

## Bytecode Decompilation Process

The `UByteCodeDecompiler` orchestrates the token-by-token decompilation of bytecode into executable UnrealScript statements.

### Decompilation Flow

```mermaid
graph TB
    Start["UFunction/UStruct.Decompile()"]
    Init["InitDecompile()<br/>ByteCodeDecompiler.cs:377-415"]
    
    Start --> Init
    
    Init --> ResetState["Reset decompiler state<br/>- Clear nest chain<br/>- Reset token index<br/>- Clear temp labels"]
    
    ResetState --> LoopStart{"CurrentTokenIndex + 1<br/>< DeserializedTokens.Count?"}
    
    LoopStart -->|Yes| NextToken["NextToken<br/>Get next token"]
    
    NextToken --> CheckDebug{"Token is<br/>DebugInfoToken?"}
    
    CheckDebug -->|Yes| DecompileNests1["DecompileNests()<br/>Output nesting structures"]
    CheckDebug -->|No| DecompileToken["token.Decompile()<br/>Generate statement"]
    
    DecompileNests1 --> LoopStart
    
    DecompileToken --> CheckSemi{"CanAddSemicolon?"}
    
    CheckSemi -->|Yes| AddSemi["Append ';'"]
    CheckSemi -->|No| DecompileNests2
    
    AddSemi --> DecompileNests2["DecompileNests()<br/>Check for closing braces"]
    
    DecompileNests2 --> CheckLabel["DecompileLabelForToken()<br/>Check for goto labels"]
    
    CheckLabel --> LoopStart
    
    LoopStart -->|No| FinalNests["DecompileNests(true)<br/>Close remaining nests"]
    
    FinalNests --> Output["Return decompiled<br/>UnrealScript code"]
```

### Initialization Phase

The `InitDecompile()` method prepares the decompiler state before processing tokens:

```
State Variables Reset:
- _NestChain (List<Nest>) - Active nesting stack
- CurrentTokenIndex = -1 - Current position in token stream
- _CanAddSemicolon = false - Whether to append semicolon
- _MustCommentStatement = false - Whether to comment out statement
- _IsWithinClassContext = false - Static member access tracking
- _TempLabels - Label references for goto statements
```

Sources: [src/ByteCodeDecompiler.cs:377-415]()

### Token Processing Loop

The main decompilation loop iterates through all deserialized tokens:

**Key Operations:**
1. **Label Processing** - Check if current position has a goto label
2. **Token Decompilation** - Call `token.Decompile()` to generate source text
3. **Nest Processing** - Insert opening/closing braces for control structures
4. **Error Handling** - Catch exceptions and output error comments

**State Tracking:**
- `_CanAddSemicolon` - Set by expression tokens to indicate statement termination
- `_MustCommentStatement` - Set to comment out invalid/redundant statements
- `PreComment` / `PostComment` - Additional metadata annotations

Sources: [src/ByteCodeDecompiler.cs:459-753]()

### Token Decompilation Patterns

**Expression Tokens** return their decompiled representation as strings:
```
FloatConst: "1.5"
StringConst: "\"Hello World\""
LocalVariable: "myVariable"
```

**Statement Tokens** coordinate with `NestManager` to create proper scoping:
```
JumpIfNotToken: "if(condition)" + creates NestBegin/NestEnd
SwitchToken: "switch(expression)" + creates Switch nest
ReturnToken: "return value;" + marks semicolon
```

**Operator Tokens** handle precedence and formatting:
```
NativeFunctionToken ("+"):
  - DecompileOperator() → "a + b"
NativeFunctionToken ("!"):
  - DecompilePreOperator() → "!condition"
```

Sources: [src/Core/Tokens/FunctionTokens.cs:42-162](), [src/Core/Tokens/JumpTokens.cs:154-458]()

---

## Control Flow Reconstruction

The `NestManager` reconstructs high-level control flow structures from low-level jump instructions.

### NestManager Architecture

```mermaid
graph TB
    subgraph "Nest Types"
        Scope["Scope<br/>Generic code block"]
        If["If<br/>Conditional block"]
        Else["Else<br/>Alternative block"]
        ForEach["ForEach<br/>Iterator loop"]
        Switch["Switch<br/>Multi-branch"]
        Case["Case<br/>Switch case"]
        Default["Default<br/>Switch default"]
        Loop["Loop<br/>Do-until/while"]
    end
    
    subgraph "Nest Lifecycle"
        Create["Token creates nest<br/>AddNest/AddNestBegin/AddNestEnd"]
        Store["Store in Nests list<br/>Sorted by Position"]
        Decompile["DecompileNests()<br/>Output at correct positions"]
        Track["Track in _NestChain<br/>Active scope stack"]
    end
    
    Create --> Store
    Store --> Decompile
    Decompile --> Track
    
    subgraph "Nest Structure"
        NestBegin["NestBegin<br/>Opening brace '{'"]
        NestEnd["NestEnd<br/>Closing brace '}'"]
        HasElseNest["HasElseNest<br/>Link to else branch"]
        
        NestBegin -.linked.- NestEnd
        NestEnd -.optional.- HasElseNest
    end
```

### Nest Types and Usage

| Nest Type | Created By | Purpose | Example Output |
|-----------|------------|---------|----------------|
| `Scope` | `FilterEditorOnlyToken` | Generic code block | `filtereditoronly { ... }` |
| `If` | `JumpIfNotToken` | Conditional execution | `if(condition) { ... }` |
| `Else` | `JumpToken` (linked) | Alternative execution | `else { ... }` |
| `ForEach` | `IteratorToken` | Iterator loop | `foreach Array(item) { ... }` |
| `Switch` | `SwitchToken` | Multi-way branch | `switch(expr) { ... }` |
| `Case` | `CaseToken` | Switch case | `case value: ...` |
| `Default` | `CaseToken` (IsDefault) | Switch default | `default: ...` |
| `Loop` | `JumpIfNotToken` (IsLoop) | Do-until loop | Implicit loop structure |

Sources: [src/ByteCodeDecompiler.cs:243-351]()

### Control Flow Detection

The decompiler detects control structures by analyzing jump patterns:

**If-Else Detection** ([src/Core/Tokens/JumpTokens.cs:416-448]())
```
Pattern:
  JumpIfNot → CodeOffsetA (condition fails, skip then-block)
  [then-block]
  Jump → CodeOffsetB (skip else-block)
  [else-block at CodeOffsetA]
  
Detection Logic:
  1. JumpIfNotToken creates If nest ending at CodeOffsetA
  2. Find Jump token at CodeOffsetA-1
  3. If Jump.CodeOffset != CodeOffsetA, likely if-else
  4. Link Jump to If's NestEnd via HasElseNest
```

**Loop Detection** ([src/Core/Tokens/JumpTokens.cs:371-380]())
```
Pattern:
  [loop body]
  JumpIfNot → StartPosition (backward jump)
  
Detection Logic:
  1. JumpIfNotToken with CodeOffset < Position
  2. Sets IsLoop = true
  3. Creates Loop nest instead of If nest
```

**Switch-Case Detection** ([src/Core/Tokens/JumpTokens.cs:472-697]())
```
Pattern:
  Switch(expr)
    Case value → JumpIfNot (skip to next case if not match)
    [case body]
    Jump → SwitchEnd (break)
    Case nextValue → ...
    Default → ...
  SwitchEnd
  
Detection Logic:
  1. SwitchToken creates Switch nest
  2. Each CaseToken creates Case nest
  3. Jump tokens check JumpsOutOfSwitch()
  4. Final Case/Default auto-closes Switch
```

Sources: [src/Core/Tokens/JumpTokens.cs:154-697]()

### Nest Stack Management

The `_NestChain` tracks the currently active nesting scopes:

**Operations:**
- `AddNestBegin()` - Push nest onto chain when opening brace is output
- `RemoveNestEnd()` - Pop nest from chain when closing brace is output
- `IsWithinNest()` - Check if currently inside a specific nest type
- `IsInNest()` - Check if top of stack is a specific nest type

**Auto-closing Logic:**
```
When a NestEnd is processed:
  1. Check if top of stack is Default nest
  2. If closing a non-Default nest, auto-close Default first
  3. Output implicit "break;" statement
  4. Check if Switch should also close
```

Sources: [src/ByteCodeDecompiler.cs:755-900]()

---

## Object Structure Decompilation

Object decompilation transforms deserialized UObjects into their UnrealScript declarations.

### Class Decompilation Pipeline

```mermaid
graph TB
    UClassDecompile["UClass.Decompile()<br/>UClassDecompiler.cs:66"]
    
    UClassDecompile --> FormatHeader["FormatHeader()<br/>Class declaration"]
    FormatHeader --> FormatCPPText["FormatCPPText()<br/>Native C++ block"]
    FormatCPPText --> FormatConstants["FormatConstants()<br/>Const declarations"]
    FormatConstants --> FormatEnums["FormatEnums()<br/>Enum definitions"]
    FormatEnums --> FormatStructs["FormatStructs()<br/>Struct definitions"]
    FormatStructs --> FormatProperties["FormatProperties()<br/>Variable declarations"]
    FormatProperties --> FormatReplication["FormatReplication()<br/>Replication block"]
    FormatReplication --> FormatFunctions["FormatFunctions()<br/>Function definitions"]
    FormatFunctions --> FormatStates["FormatStates()<br/>State definitions"]
    FormatStates --> FormatDefaultProperties["FormatDefaultProperties()<br/>DefaultProperties block"]
    
    FormatDefaultProperties --> Output["Complete .uc file"]
```

### Class Header Formatting

The `FormatHeader()` method generates the class declaration line:

**Output Format:**
```
[metadata]
class|interface Name extends SuperName [within WithinName] [implements Interfaces]
    [modifiers];
```

**Key Components:**
- **Metadata** - Tooltip, category tags from `DecompileMeta()`
- **Keyword** - "class" or "interface" based on `IsClassInterface()`
- **Inheritance** - "extends SuperName" if Super is not null
- **Within** - "within WithinName" if Within is specified
- **Implements** - Comma-separated interface list (Vengeance branch)
- **Modifiers** - Abstract, transient, native, config, etc. from `FormatFlags()`

Sources: [src/Core/Classes/UClassDecompiler.cs:100-130]()

### Class Flags Formatting

The `FormatFlags()` method outputs class modifiers:

| Flag | Condition | Output |
|------|-----------|--------|
| Abstract | `ClassFlags & Abstract` | `abstract` |
| Transient | `ClassFlags & Transient` | `transient` |
| Native | `ObjectFlags & Native` | `native` or `native(ClassName)` |
| Config | `ClassFlags & Config` | `config` or `config(ConfigName)` |
| EditInlineNew | `ClassFlags & EditInlineNew` | `editinlinenew` |
| Placeable | `ClassFlags & Placeable` (if Actor) | `placeable` or `notplaceable` |
| HideDropDown | `ClassFlags & HideDropDown` | `hidedropdown` |

Sources: [src/Core/Classes/UClassDecompiler.cs:180-456]()

### Replication Block Formatting

The `FormatReplication()` method reconstructs network replication rules:

**Process:**
1. Collect replicated properties (`PropertyFlags.Net` && `RepOffset != ushort.MaxValue`)
2. Collect replicated functions (`FunctionFlags.Net` && `RepOffset != ushort.MaxValue`, pre-UE3)
3. Group by `RepKey` (RepOffset + RepReliable)
4. For each group:
   - Jump to RepOffset in bytecode
   - Decompile condition expression
   - Output: `[reliable|unreliable] if(condition) property1, property2;`

**Output Format:**
```
replication
{
    // Pos:0x123
    reliable if(Role == ROLE_Authority)
        Health, Armor;
    
    if(bNetOwner)
        OwnerProperty;
}
```

Sources: [src/Core/Classes/UClassDecompiler.cs:461-592]()

---

## Function Decompilation

Function decompilation generates complete function definitions including signatures, local variables, and executable code.

### Function Structure

```mermaid
graph TB
    UFunctionDecompile["UFunction.Decompile()<br/>UFunctionDecompiler.cs:22"]
    
    UFunctionDecompile --> FormatHeader["FormatHeader()<br/>Function signature"]
    UFunctionDecompile --> FormatCode["FormatCode()<br/>Body or declaration"]
    
    FormatHeader --> FormatFlags["FormatFlags()<br/>Modifiers"]
    FormatHeader --> ReturnType["ReturnProperty.GetFriendlyType()"]
    FormatHeader --> FormatParms["FormatParms()<br/>Parameter list"]
    
    FormatCode --> FormatLocals["FormatLocals()<br/>Local variable declarations"]
    FormatCode --> DecompileScript["DecompileScript()<br/>Bytecode → statements"]
    
    DecompileScript --> ByteCodeMgr["ByteCodeManager.Decompile()"]
    
    FormatLocals --> Output["Function definition"]
    ByteCodeMgr --> Output
```

### Function Flags Formatting

The `FormatFlags()` method outputs function modifiers in a specific order:

**Modifier Order:**
1. Access: `private`, `protected`, `public`
2. Network: `reliable`/`unreliable` + `client`/`server`
3. Native: `native` or `native(NativeToken)`
4. Execution: `static`, `final`, `simulated`, `exec`
5. Type: `event`, `delegate`, `operator(Precedence)`, `preoperator`, `postoperator`
6. Default: `function` (if not event/delegate/operator)
7. Modifiers: `const`, `iterator`, `latent`, `singular`, `invariant`

Sources: [src/Core/Classes/UFunctionDecompiler.cs:32-254]()

### Parameter Formatting

The `FormatParms()` method generates the parameter list:

**Process:**
1. Enumerate all `UProperty` fields with `PropertyFlag.Parm` (excluding `ReturnParm`)
2. For each parameter:
   - Call `property.Decompile()` to get type and modifiers
   - If `OptionalParm` and bytecode available:
     - Deserialize `DefaultParameterToken`
     - Append: `= defaultExpression`
   - Separate multiple parameters with `, `

**Output Examples:**
```
() - No parameters
(int x, float y) - Required parameters
(optional int count = 10) - Optional with default
(out string result, optional bool flag) - Mixed modifiers
```

Sources: [src/Core/Classes/UFunctionDecompiler.cs:281-326]()

### Code Body Formatting

The `FormatCode()` method generates the function body:

**Process:**
1. Increase indentation (`UDecompilingState.AddTabs(1)`)
2. Format local variables: `FormatLocals()`
3. Decompile bytecode: `DecompileScript()` via `ByteCodeManager.Decompile()`
4. Restore indentation (`UDecompilingState.RemoveTabs(1)`)
5. If empty locals and code, return empty string (declaration only)
6. Otherwise, wrap in braces: `{ locals + code }`

**Empty Function Detection:**
- If both `FormatLocals()` and `DecompileScript()` return empty strings
- Function signature followed by `;` instead of `{ }`
- Indicates abstract, native-only, or interface function

Sources: [src/Core/Classes/UFunctionDecompiler.cs:328-362]()

---

## Property Decompilation

Property decompilation generates variable declarations with complete flag specifications.

### Property Structure

```mermaid
graph TB
    UPropertyDecompile["UProperty.Decompile()<br/>UPropertyDecompiler.cs:19"]
    
    UPropertyDecompile --> PreDecompile["PreDecompile()<br/>FormatTooltipMetaData()"]
    UPropertyDecompile --> FormatFlags["FormatFlags()<br/>Access and modifiers"]
    UPropertyDecompile --> GetFriendlyType["GetFriendlyType()<br/>Type name"]
    UPropertyDecompile --> Name["Property Name"]
    UPropertyDecompile --> FormatSize["FormatSize()<br/>Array dimensions"]
    UPropertyDecompile --> DecompileEditorData["DecompileEditorData()<br/>Editor metadata"]
    UPropertyDecompile --> DecompileMeta["DecompileMeta()<br/>Additional metadata"]
    UPropertyDecompile --> PostDecompile["PostDecompile()<br/>Post-semicolon content"]
    
    FormatFlags --> FormatAccess["FormatAccess()<br/>private/protected"]
    FormatFlags --> ParameterFlags["Parameter flags<br/>const, out, optional, coerce, skip"]
    FormatFlags --> PropertyFlags["Property flags<br/>native, const, config, etc."]
    
    PreDecompile --> Output["Property declaration"]
    FormatFlags --> Output
    GetFriendlyType --> Output
    Name --> Output
    FormatSize --> Output
    DecompileEditorData --> Output
    DecompileMeta --> Output
    PostDecompile --> Output
```

### Property Flags Formatting

The `FormatFlags()` method handles two distinct contexts:

**Function Parameter Context** (`Outer is UFunction && PropertyFlag.Parm`)
```
Flags processed:
- const (UE3+)
- coerce
- optional
- out
- skip
- (ReturnParm is implicit, not output)
```

**Class Variable Context** (not a parameter)
```
Flags processed (in order):
- Access: private, protected, privatewrite, protectedwrite
- Replication: repnotify, repnotify(FunctionName)
- Storage: noclear, noimport, databinding
- Editor: edithide, edittextbox, editconst, editfixedsize, editconstarray
- Behavior: interp, nontransactional, duplicatetransient, editoronly
- Network: crosslevelpassive, crosslevelactive, archetype, notforconsole, repretry
- Serialization: serializetext, native, const, noexport/export, editinline variants
- Config: globalconfig, config, config(ConfigName), localized
- Persistence: transient, travel, input, deprecated
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:80-570]()

### Array Size Formatting

The `FormatSize()` method handles static array declarations:

**Logic:**
```
if (!_IsArray) return empty string
if (ArrayEnum != null) return "[EnumName]"
else return "[ArrayDim]"
```

**Examples:**
```
var int SingleValue;           // No array
var int Values[10];            // Static array with literal size
var int Flags[EMyEnum];        // Static array with enum size
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:49-60]()

### Property Type Formatting

Property types are formatted by their specific subclasses:

| Property Type | GetFriendlyType() Output | Example |
|---------------|--------------------------|---------|
| `UIntProperty` | `"int"` | `var int Count;` |
| `UFloatProperty` | `"float"` | `var float Distance;` |
| `UBoolProperty` | `"bool"` | `var bool bEnabled;` |
| `UStrProperty` | `"string"` | `var string Name;` |
| `UNameProperty` | `"name"` | `var name Tag;` |
| `UObjectProperty` | `Class.Name` | `var Actor Target;` |
| `UStructProperty` | `Struct.Name` | `var Vector Location;` |
| `UArrayProperty` | `"array<InnerType>"` | `var array<int> Items;` |
| `UDelegateProperty` | `"delegate<Signature>"` | `var delegate<OnEvent> Handler;` |

Sources: Property-specific implementations in [src/Core/Classes/Props/]()

---

## Output Formatting

The decompilation system maintains consistent formatting through global state management and configuration.

### Indentation Management

The `UDecompilingState` static class manages indentation levels:

**API:**
- `UDecompilingState.Tabs` - Current indentation string
- `UDecompilingState.AddTab()` - Increase indentation by one level
- `UDecompilingState.RemoveTab()` - Decrease indentation by one level
- `UDecompilingState.AddTabs(count)` - Increase by multiple levels
- `UDecompilingState.RemoveTabs(count)` - Decrease by multiple levels

**Configuration:**
- Indentation character/string defined in `UnrealConfig.Indention`
- Default: tab character (`"\t"`)

### Brace Formatting

The `UnrealConfig` class provides brace formatting methods:

**API:**
- `UnrealConfig.PrintBeginBracket()` - Returns opening brace with newline
- `UnrealConfig.PrintEndBracket()` - Returns closing brace with newline

**Default Format:**
```
\r\n{UDecompilingState.Tabs}{
\r\n{UDecompilingState.Tabs}}
```

### Comment Annotations

The decompiler can inject comments for additional context:

**PreComment** - Output before the statement:
```
Decompiler.PreComment = "// End:0x123";
```

**PostComment** - Output after the statement:
```
Decompiler.PostComment = " // Explicit Continue";
```

**Statement Commenting** - Comment out entire statements:
```
Decompiler._MustCommentStatement = true;
// Output: //return;
```

### Label Formatting

Goto labels are formatted using `UDecompilingState.OffsetLabelName()`:

**Format:**
```
State Labels: StateName:
Jump Labels:  J0x{Offset:X}:
```

**Example:**
```
Begin:
    // State code
    goto J0x123;
    
J0x123:
    // Jump destination
```

Sources: [src/ByteCodeDecompiler.cs:805-822]()

---

## Error Handling

The decompilation system includes comprehensive error handling to gracefully degrade when encountering malformed or unsupported bytecode.

### Error Recovery Strategies

**Token Decompilation Errors** ([src/ByteCodeDecompiler.cs:568-587]()):
```
Try:
  tokenOutput = token.Decompile()
Catch:
  Output multi-line comment:
    /* Statement decompilation error: {exception.Message}
         {FormatAndDecompileTokens()} // Nested token details
    */
  Continue with: /*@Error*/
```

**Nest Formatting Errors** ([src/ByteCodeDecompiler.cs:709-718]()):
```
Try:
  DecompileNests()
Catch:
  Output: // Failed to format nests!:{exception}
  Include: // {Nests.Count} & {LastNest}
```

**Complete Decompilation Failure** ([src/ByteCodeDecompiler.cs:736-746]()):
```
Catch:
  Output:
    // Cannot recover from this decompilation error.
    // Error: {exception.Message}
    // Token Index: {CurrentTokenIndex} / {DeserializedTokens.Count}
```

### Diagnostic Output

When `DEBUG_TOKENPOSITIONS` is defined, the decompiler outputs detailed token information:

```
[TokenType1 (0xOp1), TokenType2 (0xOp2)]
(+0x123  0x456)
statement;
```

This includes:
- Token type names and opcodes
- Position and size information
- Original statement output

Sources: [src/ByteCodeDecompiler.cs:643-682]()

---

# Page: Class Decompilation

# Class Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)

</details>



Class decompilation is the process of converting a deserialized `UClass` object back into human-readable UnrealScript source code. This transformation reconstructs the original class declaration, including its header, flags, member declarations, and embedded code blocks.

For information about function decompilation within classes, see [Function Decompilation](#4.2). For property-specific decompilation, see [Property Decompilation](#4.3). For bytecode and control flow reconstruction, see [Bytecode Token System](#4.4) and [Nest Manager and Control Flow](#4.5).

## Decompilation Pipeline

The `UClass.Decompile()` method orchestrates the entire class decompilation process through a series of formatting methods that build the final source text sequentially.

```mermaid
graph TD
    Start["UClass.Decompile()"] --> Header["FormatHeader()"]
    Header --> CPPText["FormatCPPText()"]
    CPPText --> Constants["FormatConstants()"]
    Constants --> Enums["FormatEnums()"]
    Enums --> Structs["FormatStructs()"]
    Structs --> Properties["FormatProperties()"]
    Properties --> Replication["FormatReplication()"]
    Replication --> Functions["FormatFunctions()"]
    Functions --> States["FormatStates()"]
    States --> Defaults["FormatDefaultProperties()"]
    Defaults --> Output["UnrealScript Source"]
    
    Header --> HeaderDetails["Class declaration<br/>Metadata<br/>Extends/Within/Implements<br/>Class flags"]
    Properties --> PropDetails["Variable declarations<br/>Category grouping<br/>Property flags"]
    Functions --> FuncDetails["Function signatures<br/>Parameters<br/>Code bodies"]
    States --> StateDetails["State declarations<br/>State functions<br/>Label tables"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:66-80]()

The decompilation process follows a strict ordering that mirrors UnrealScript's syntax requirements:

```mermaid
sequenceDiagram
    participant Client
    participant UClass
    participant Formatter
    participant StringBuilder
    
    Client->>UClass: Decompile()
    UClass->>Formatter: FormatHeader()
    Formatter->>StringBuilder: Append class declaration
    UClass->>Formatter: FormatCPPText()
    Formatter->>StringBuilder: Append cpptext block
    UClass->>Formatter: FormatConstants()
    Formatter->>StringBuilder: Append const declarations
    UClass->>Formatter: FormatEnums()
    Formatter->>StringBuilder: Append enum definitions
    UClass->>Formatter: FormatStructs()
    Formatter->>StringBuilder: Append struct definitions
    UClass->>Formatter: FormatProperties()
    Formatter->>StringBuilder: Append var declarations
    UClass->>Formatter: FormatReplication()
    Formatter->>StringBuilder: Append replication block
    UClass->>Formatter: FormatFunctions()
    Formatter->>StringBuilder: Append function definitions
    UClass->>Formatter: FormatStates()
    Formatter->>StringBuilder: Append state definitions
    UClass->>Formatter: FormatDefaultProperties()
    Formatter->>StringBuilder: Append defaultproperties block
    StringBuilder-->>Client: Complete source text
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:66-80]()

## Header Generation

The class header declares the class identity, inheritance relationships, and modifiers. The `FormatHeader()` method constructs this declaration line.

### Class Declaration Syntax

```mermaid
graph LR
    Header["Class Header"] --> Type["class/interface"]
    Type --> Name["ClassName"]
    Name --> Meta["Metadata"]
    Meta --> Extends["extends SuperClass"]
    Extends --> Within["within OuterClass"]
    Within --> Implements["implements Interfaces"]
    Implements --> Flags["Class Flags"]
    
    Name -.->|IsClassInterface| Interface["interface Name"]
    Name -.->|Regular class| Class["class Name"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:100-130]()

The header construction logic:

| Component | Condition | Format |
|-----------|-----------|--------|
| Type | `IsClassInterface()` | `interface` |
| Type | Regular class | `class` |
| Metadata | Has meta data | Metadata comment block before class |
| Extends | `Super != null` | `extends SuperName` |
| Within | `IsClassWithin()` | `within WithinName` |
| Implements | Vengeance build with interfaces | `implements Interface1, Interface2...` |
| Flags | Various flag checks | Indented flag declarations |

**Sources:** [src/Core/Classes/UClassDecompiler.cs:100-130]()

### Interface vs Class Determination

The decompiler distinguishes between interfaces and regular classes:

```mermaid
graph TD
    Check["IsClassInterface()"] --> HasFlag{"HasClassFlag<br/>(ExportStructs)"}
    HasFlag -->|Yes & V>=300| Interface["Output: interface"]
    HasFlag -->|No| Class["Output: class"]
    HasFlag -->|Yes & V<300| ExportStructs["exportstructs flag"]
    
    Interface --> NoSuper{"Super == Object?"}
    NoSuper -->|Yes| SkipExtends["Skip extends"]
    NoSuper -->|No| AddExtends["Add extends"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:102-115](), [src/Core/Classes/UClassDecompiler.cs:304-307]()

## Class Flags

Class flags modify the behavior and characteristics of a class. The `FormatFlags()` method translates binary flags into their UnrealScript keywords.

### Flag Mapping Table

| Flag | Keyword | Description | Version Requirements |
|------|---------|-------------|---------------------|
| `Abstract` | `abstract` | Class cannot be instantiated | All versions |
| `Transient` | `transient` | Class not saved to disk | All versions |
| `Native` | `native` | Class implemented in C++ | All versions |
| `NativeOnly` | `nativeonly` | Pure native, no script | All versions |
| `NativeReplication` | `nativereplication` | Native replication code | All versions |
| `Config` | `config(ConfigName)` | Class properties saved to config | All versions |
| `ParseConfig` | `parseconfig` | Parse commandline config | All versions |
| `PerObjectConfig` | `perobjectconfig` | Per-instance config | All versions |
| `EditInlineNew` | `editinlinenew` | Editable inline instances | UE3+ (DNF different) |
| `CollapseCategories` | `collapsecategories` | No category grouping | All versions |
| `NoExport` | `noexport` | Don't export to C++ header | All versions |
| `Placeable` | `placeable` | Can be placed in editor | V >= PlaceableVersion |
| `SafeReplace` | `safereplace` | Safe to replace instances | All versions |
| `HideDropDown` | `hidedropdown` | Hide from dropdown lists | All versions |
| `CacheExempt` | `cacheexempt` | Exempt from package cache | UT2004 only |
| `ForceScriptOrder` | `forcescriptorder(bool)` | Enforce compilation order | V >= 749 |
| `DLLBind` | `dllbind(DLLName)` | Bind to external DLL | Has DLLBindName |

**Sources:** [src/Core/Classes/UClassDecompiler.cs:180-383]()

### Flag Processing Flow

```mermaid
graph TD
    Start["FormatFlags()"] --> Abstract{"Abstract?"}
    Abstract -->|Yes| AddAbstract["output += 'abstract'"]
    Abstract -->|No| Transient
    
    Transient{"Transient?"} -->|Yes| AddTransient["output += 'transient'"]
    Transient -->|No| CheckParent{"Parent Transient?"}
    CheckParent -->|Yes| AddNoTransient["output += 'notransient'"]
    CheckParent -->|No| Native
    
    Native{"Native?"} -->|Yes| CheckToken{"NativeToken?"}
    CheckToken -->|Has Token| NativeWithToken["output += 'native(Token)'"]
    CheckToken -->|No Token| NativeOnly["output += 'native'"]
    Native -->|No| Config
    
    Config{"Config?"} -->|Yes| CheckConfigName{"ConfigName?"}
    CheckConfigName -->|System/None| AddConfig["output += 'config'"]
    CheckConfigName -->|Other| AddConfigName["output += 'config(Name)'"]
    Config -->|No| MoreFlags["...More Flags..."]
    
    MoreFlags --> NameGroups["FormatNameGroups()"]
    NameGroups --> End["Return formatted flags"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:180-498]()

### Special Flag Handling

Certain flags require special logic or version checks:

```mermaid
graph TD
    Placeable["Placeable Flag"] --> VersionCheck{"Version >= PlaceableVersion?"}
    VersionCheck -->|Yes| PlaceableLogic{"Extends Actor?"}
    PlaceableLogic -->|Yes| OutputPlaceable{"Flag Set?"}
    OutputPlaceable -->|Yes| AddPlace["placeable"]
    OutputPlaceable -->|No| AddNotPlace["notplaceable"]
    PlaceableLogic -->|No| Skip["Skip"]
    VersionCheck -->|No| OldLogic{"NoUserCreate?"}
    OldLogic -->|Yes| AddNoUser["nousercreate"]
    
    EditInline["EditInlineNew"] --> DNFCheck{"Build == DNF?"}
    DNFCheck -->|Yes| DNFBit["Check 0x4000 bit"]
    DNFCheck -->|No| StandardBit["Standard bit"]
    
    DNFBit --> ParentCheck{"Parent has flag?"}
    ParentCheck -->|Yes| NoteEdit["noteditinlinenew"]
    ParentCheck -->|No| EditInlineOut["editinlinenew"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:315-342](), [src/Core/Classes/UClassDecompiler.cs:284-300]()

### Name Groups

Classes can declare multiple name groups for editor organization:

```mermaid
graph LR
    Groups["Name Groups"] --> DontSort["DontSortCategories"]
    Groups --> Hide["HideCategories"]
    Groups --> AutoExpand["AutoExpandCategories"]
    Groups --> AutoCollapse["AutoCollapseCategories"]
    Groups --> ClassGroups["ClassGroups"]
    
    DontSort --> Format1["dontsortcategories(Cat1,Cat2)"]
    Hide --> Format2["hidecategories(Cat1,Cat2)"]
    AutoExpand --> Format3["autoexpandcategories(Cat1,Cat2)"]
    AutoCollapse --> Format4["autocollapsecategories(Cat1,Cat2)"]
    ClassGroups --> Format5["classgroup(Group1,Group2)"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:132-178](), [src/Core/Classes/UClassDecompiler.cs:393-411]()

## Member Section Decompilation

After the header, the class body contains various member declarations organized by type.

### Constants Section

Constants are decompiled through `FormatConstants()`:

```mermaid
graph TD
    FormatConst["FormatConstants()"] --> EnumFields["EnumerateFields<UConst>()"]
    EnumFields --> Loop["For each constant"]
    Loop --> CheckCondition{"ShouldDecompile()?"}
    CheckCondition -->|Yes| AddConst["Append const declaration"]
    CheckCondition -->|No| Skip["Skip"]
    AddConst --> Loop
    Loop --> End["Return formatted constants"]
```

Output format: `const ConstName = Value;`

**Sources:** [src/Core/Classes/UClassDecompiler.cs:500-511]()

### Enums Section

Enums are decompiled through `FormatEnums()`:

```mermaid
graph TD
    FormatEnum["FormatEnums()"] --> EnumFields["EnumerateFields<UEnum>()"]
    EnumFields --> Loop["For each enum"]
    Loop --> CheckCondition{"ShouldDecompile()?"}
    CheckCondition -->|Yes| AddEnum["Append enum definition"]
    CheckCondition -->|No| Skip["Skip"]
    AddEnum --> Loop
    Loop --> End["Return formatted enums"]
    
    AddEnum --> EnumBody["enum Name { ... }"]
```

Output format:
```
enum EnumName
{
    Value1,
    Value2
};
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:513-531]()

### Structs Section

Structs are decompiled through `FormatStructs()`:

```mermaid
graph TD
    FormatStruct["FormatStructs()"] --> EnumFields["EnumerateFields<UStruct>()"]
    EnumFields --> Filter["Filter IsPureStruct()"]
    Filter --> Loop["For each struct"]
    Loop --> CheckCondition{"ShouldDecompile()?"}
    CheckCondition -->|Yes| AddStruct["Append struct definition"]
    CheckCondition -->|No| Skip["Skip"]
    AddStruct --> Loop
    Loop --> End["Return formatted structs"]
    
    AddStruct --> StructDef["struct Name extends Super { ... }"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:533-553]()

### Properties Section

Properties are organized by category and decompiled through `FormatProperties()`:

```mermaid
graph TD
    FormatProps["FormatProperties()"] --> EnumFields["EnumerateFields<UProperty>()"]
    EnumFields --> Filter["Filter !IsParm()"]
    Filter --> GroupByCat["Group by CategoryName"]
    GroupByCat --> Loop["For each category"]
    Loop --> OutputCat["var(Category)"]
    OutputCat --> PropLoop["For each property"]
    PropLoop --> PreDecomp["prop.PreDecompile()"]
    PreDecomp --> MainDecomp["prop.Decompile()"]
    MainDecomp --> PostDecomp["prop.PostDecompile()"]
    PostDecomp --> PropLoop
    PropLoop --> Loop
    Loop --> End["Return formatted properties"]
```

Output format:
```
var(Category) Type PropertyName;
var int SimpleProperty;
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:555-630]()

### Category Grouping Logic

```mermaid
graph TD
    Props["All Properties"] --> HasCat{"Has CategoryName?"}
    HasCat -->|Yes| CatGroup["Group by category"]
    HasCat -->|No| DefaultCat["No category group"]
    
    CatGroup --> OutputFormat["var(CategoryName) props..."]
    DefaultCat --> SimpleFormat["var props..."]
    
    Editable{"Editable flag?"}
    Editable -->|Yes| ShowCat["Show category"]
    Editable -->|No| HideCat["Hide from var() syntax"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:555-630]()

## Replication Block

The replication block specifies which properties and functions replicate over the network. It's decompiled through `FormatReplication()`:

```mermaid
graph TD
    FormatRepl["FormatReplication()"] --> CheckCode{"ByteCodeManager?"}
    CheckCode -->|No| Return["Return empty"]
    CheckCode -->|Yes| DecompScript["DecompileScript()"]
    DecompScript --> CheckEmpty{"Code empty?"}
    CheckEmpty -->|Yes| Return
    CheckEmpty -->|No| WrapBlock["Wrap in replication { }"]
    WrapBlock --> Output["Return replication block"]
```

Output format:
```
replication
{
    reliable if (Role == ROLE_Authority)
        ReplicatedVar;
}
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:632-643]()

## Functions Section

Functions are decompiled through `FormatFunctions()`:

```mermaid
graph TD
    FormatFunc["FormatFunctions()"] --> EnumFields["EnumerateFields<UFunction>()"]
    EnumFields --> Loop["For each function"]
    Loop --> CheckCondition{"ShouldDecompile()?"}
    CheckCondition -->|Yes| DecompFunc["function.Decompile()"]
    CheckCondition -->|No| Skip["Skip"]
    DecompFunc --> Append["Append to output"]
    Append --> Loop
    Loop --> End["Return formatted functions"]
```

Function decompilation is detailed in [Function Decompilation](#4.2).

**Sources:** [src/Core/Classes/UClassDecompiler.cs:645-669]()

## States Section

States are decompiled through `FormatStates()`:

```mermaid
graph TD
    FormatState["FormatStates()"] --> EnumFields["EnumerateFields<UState>()"]
    EnumFields --> Filter["Filter out base class"]
    Filter --> Loop["For each state"]
    Loop --> CheckCondition{"ShouldDecompile()?"}
    CheckCondition -->|Yes| DecompState["state.Decompile()"]
    CheckCondition -->|No| Skip["Skip"]
    DecompState --> Append["Append to output"]
    Append --> Loop
    Loop --> End["Return formatted states"]
```

Output format:
```
state StateName extends ParentState
{
    ignores Function1, Function2;
    
    function StateFunction()
    {
        // code
    }
}
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:671-705]()

## Default Properties

The defaultproperties block contains initial values for properties. It's decompiled through `FormatDefaultProperties()`:

```mermaid
graph TD
    FormatDefaults["FormatDefaultProperties()"] --> HasDefaults{"Has default properties?"}
    HasDefaults -->|No| Return["Return empty"]
    HasDefaults -->|Yes| BeginBlock["defaultproperties {"]
    BeginBlock --> Loop["For each property"]
    Loop --> FormatProp["DecompileDefaultProperty()"]
    FormatProp --> Append["Append to output"]
    Append --> Loop
    Loop --> EndBlock["Close brace }"]
    EndBlock --> Output["Return block"]
```

Output format:
```
defaultproperties
{
    PropertyName=Value
    ArrayProperty(0)=FirstElement
    StructProperty=(Field1=Value1,Field2=Value2)
}
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:707-728]()

## CPPText Block

The cpptext block contains C++ code embedded in the class. It's decompiled through `FormatCPPText()`:

```mermaid
graph TD
    FormatCPP["FormatCPPText()"] --> HasCppText{"CppText != null?"}
    HasCppText -->|No| Return["Return empty"]
    HasCppText -->|Yes| OpenBlock["cpptext {"]
    OpenBlock --> GetText["CppText.GetString()"]
    GetText --> CloseBlock["Close brace }"]
    CloseBlock --> Output["Return block"]
```

Output format:
```
cpptext
{
    // C++ code here
}
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:730-751]()

## Decompilation Context

The decompilation process operates within a global context managed by `UDecompilingState`:

```mermaid
graph TD
    Context["UDecompilingState"] --> Tabs["Tab Indentation"]
    Context --> NestLevel["Nesting Depth"]
    Context --> StateStack["State Stack"]
    
    Tabs --> AddTabs["AddTabs(count)"]
    Tabs --> RemoveTabs["RemoveTabs(count)"]
    
    AddTabs --> IndentInc["Increase indentation"]
    RemoveTabs --> IndentDec["Decrease indentation"]
    
    NestLevel --> TrackNesting["Track nesting level"]
    StateStack --> PushState["PushState()"]
    StateStack --> PopState["PopState()"]
```

**Sources:** [src/Core/Classes/UFunctionDecompiler.cs:330-331]()

## Version and Build-Specific Handling

Different engine versions and game builds require special handling:

```mermaid
graph TD
    Decompile["Decompile()"] --> CheckBuild{"Package.Build"}
    CheckBuild -->|DNF| DNFLogic["Duke Nukem Forever flags"]
    CheckBuild -->|Vengeance| VGLogic["Implements interfaces"]
    CheckBuild -->|Batman| BatmanLogic["Custom flag mappings"]
    CheckBuild -->|Borderlands| BLLogic["Swapped ordering"]
    CheckBuild -->|Default| StandardLogic["Standard decompilation"]
    
    DNFLogic --> CustomFlags["Custom flag bits"]
    VGLogic --> Implements["Vengeance_Implements"]
    BatmanLogic --> FlagRemap["Remap flag positions"]
    BLLogic --> OrderFix["Adjust member order"]
```

Key version-specific features:

| Build | Special Handling | Location |
|-------|------------------|----------|
| DNF | Custom flag bits, different EditInlineNew position | [src/Core/Classes/UClassDecompiler.cs:254-260](), [src/Core/Classes/UClassDecompiler.cs:284-300]() |
| Vengeance | Implements interfaces support | [src/Core/Classes/UClassDecompiler.cs:121-127]() |
| Batman | Flag position remapping | [src/Core/Classes/UClass.cs:413-421]() |
| Borderlands | Children before ScriptText | [src/Core/Classes/UStruct.cs:98-112]() |
| Gigantic | Custom flag values | [src/Core/Classes/UClassDecompiler.cs:429-440]() |

**Sources:** [src/Core/Classes/UClassDecompiler.cs:100-751](), [src/Core/Classes/UClass.cs:145-625]()

## Metadata and Comments

Classes can have metadata and tooltip comments that precede declarations:

```mermaid
graph TD
    Meta["DecompileMeta()"] --> HasMeta{"Has metadata?"}
    HasMeta -->|Yes| FormatMeta["Format meta tags"]
    HasMeta -->|No| Empty["Return empty"]
    
    FormatMeta --> Tooltip["FormatTooltipMetaData()"]
    Tooltip --> Output["/**\n * Tooltip text\n */"]
    
    Meta --> ClassMeta["Class-level metadata"]
    Meta --> PropMeta["Property-level metadata"]
    Meta --> FuncMeta["Function-level metadata"]
```

**Sources:** [src/Core/Classes/UClassDecompiler.cs:104-107]()

---

# Page: Function Decompilation

# Function Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



Function decompilation transforms `UFunction` objects into human-readable UnrealScript function declarations and implementations. This process reconstructs function signatures, modifiers, parameters, local variables, and executable code from serialized bytecode.

For information about class-level decompilation that encompasses functions, see [Class Decompilation](#4.1). For details on bytecode token processing, see [Bytecode Token System](#4.4). For property decompilation used in function parameters and locals, see [Property Decompilation](#4.3).

## Overview

Function decompilation occurs through `UFunction.Decompile()`, which produces output in the format:

```
[FLAGS] function [RETURN_TYPE] NAME([PARAMETERS]) [const]
{
    [LOCAL VARIABLES]
    
    [BYTECODE]
}
```

The decompilation process operates in three distinct phases: header formatting (flags, return type, name, parameters), locals formatting (local variable declarations), and code formatting (bytecode decompilation to statements).

Sources: [src/Core/Classes/UFunctionDecompiler.cs:22-30]()

## Function Decompilation Architecture

```mermaid
flowchart TD
    UFunction["UFunction"]
    Decompile["Decompile()"]
    FormatHeader["FormatHeader()"]
    FormatCode["FormatCode()"]
    
    FormatFlags["FormatFlags()"]
    FormatParms["FormatParms()"]
    FormatLocals["FormatLocals()"]
    DecompileScript["DecompileScript()"]
    
    ByteCodeMgr["ByteCodeManager<br/>(UByteCodeDecompiler)"]
    TokenSystem["Token System"]
    
    Output["UnrealScript Text"]
    
    UFunction --> Decompile
    Decompile --> FormatHeader
    Decompile --> FormatCode
    
    FormatHeader --> FormatFlags
    FormatHeader --> FormatParms
    
    FormatCode --> FormatLocals
    FormatCode --> DecompileScript
    
    DecompileScript --> ByteCodeMgr
    ByteCodeMgr --> TokenSystem
    
    FormatHeader --> Output
    FormatCode --> Output
    
    style UFunction fill:#f9f9f9
    style ByteCodeMgr fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: Function Decompilation Flow**

The decompilation process begins with `UFunction.Decompile()` which orchestrates three major subsystems: header formatting produces the function declaration line, locals formatting generates variable declarations for function-local variables, and code decompilation invokes the bytecode decompiler to reconstruct executable statements.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:22-30](), [src/Core/Classes/UFunctionDecompiler.cs:256-279](), [src/Core/Classes/UFunctionDecompiler.cs:328-362]()

## Header Formatting

### Function Modifiers and Flags

The `FormatFlags()` method converts `FunctionFlags` into UnrealScript modifiers. The decompilation handles access modifiers, network replication directives, and function-type keywords in a specific order to produce valid syntax.

```mermaid
flowchart LR
    FunctionFlags["FunctionFlags<br/>(64-bit value)"]
    
    Access["Access Modifiers<br/>private/protected"]
    Network["Network Modifiers<br/>reliable/unreliable<br/>client/server"]
    Execution["Execution Modifiers<br/>native/static/final"]
    Type["Function Type<br/>event/delegate/operator"]
    
    Output["Formatted String"]
    
    FunctionFlags --> Access
    FunctionFlags --> Network
    FunctionFlags --> Execution
    FunctionFlags --> Type
    
    Access --> Output
    Network --> Output
    Execution --> Output
    Type --> Output
```

**Diagram: Function Flag Processing Order**

The flag formatting logic evaluates flags in a specific order: access modifiers (private/protected), network modifiers (reliable/unreliable/client/server), execution modifiers (native/static/final/simulated/exec), and function type keywords (event/delegate/operator). The system ensures mutually exclusive modifiers are handled correctly and that the base keyword "function" is only emitted for normal functions.

| Flag Category | Example Flags | UnrealScript Output |
|--------------|---------------|-------------------|
| Access | `Private`, `Protected` | `private`, `protected` |
| Network | `Net`, `NetReliable`, `NetClient` | `reliable client` |
| Native | `Native` | `native(123)` or `native` |
| Execution | `Static`, `Final`, `Simulated` | `static final simulated` |
| Function Type | `Event`, `Delegate`, `Operator` | `event`, `delegate`, `operator(42)` |
| Modifiers | `Latent`, `Singular`, `Exec` | `latent singular exec` |

Sources: [src/Core/Classes/UFunctionDecompiler.cs:32-254]()

### Return Type and Name

The header includes an optional return type derived from `ReturnProperty`, which is a `UProperty` marked with `PropertyFlag.ReturnParm`. The function's friendly name is used rather than its internal name to support operator overloading and special function types.

```mermaid
flowchart LR
    UFunction["UFunction"]
    
    ReturnProperty["ReturnProperty<br/>(UProperty)"]
    FriendlyName["FriendlyName"]
    
    GetFriendlyType["GetFriendlyType()"]
    FormatParms["FormatParms()"]
    
    Header["Function Header"]
    
    UFunction --> ReturnProperty
    UFunction --> FriendlyName
    
    ReturnProperty --> GetFriendlyType
    GetFriendlyType --> Header
    FriendlyName --> Header
    FormatParms --> Header
```

**Diagram: Function Header Components**

The return type is extracted by finding the property marked with `ReturnParm` flag among the function's fields. The `FriendlyName` property provides the operator symbol for operator functions (e.g., "+" instead of "Add") or the regular function name for standard functions.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:256-279]()

## Parameter Formatting

### Parameter List Construction

The `FormatParms()` method iterates through properties marked with `PropertyFlag.Parm` (excluding the return parameter) to construct the parameter list. Each parameter is decompiled using its property's `Decompile()` method, which includes flag modifiers like `out`, `optional`, and `coerce`.

```mermaid
flowchart TD
    EnumerateFields["EnumerateFields<UProperty>()"]
    FilterParms["Filter: IsParm() && !ReturnParm"]
    
    CheckOptional{"HasOptionalParamData()"}
    
    StandardPath["Standard Parameter<br/>Decompile()"]
    OptionalPath["Optional Parameter<br/>with Default Value"]
    
    ByteCodeMgr["ByteCodeManager<br/>.NextToken"]
    DefaultToken["DefaultParameterToken"]
    DecompileDefault["Decompile Default<br/>Expression"]
    
    FormatOutput["param = defaultValue"]
    
    EnumerateFields --> FilterParms
    FilterParms --> CheckOptional
    
    CheckOptional -->|No Optional Data| StandardPath
    CheckOptional -->|Has Optional Data| OptionalPath
    
    OptionalPath --> ByteCodeMgr
    ByteCodeMgr --> DefaultToken
    DefaultToken --> DecompileDefault
    DecompileDefault --> FormatOutput
```

**Diagram: Parameter List Construction with Optional Defaults**

Parameter formatting handles two distinct cases: standard parameters that are simply decompiled with their flags and type information, and optional parameters that require reading default value expressions from the function's bytecode. The optional parameter handling integrates with the bytecode manager to extract and decompile default value expressions.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:281-326]()

### Optional Parameter Defaults

Functions with `FunctionFlag.HasOptionalParms` store default value expressions in their bytecode. These are represented by `DefaultParameterToken` instances that precede the main function body.

The structure in bytecode:

| Bytecode Element | Description |
|-----------------|-------------|
| `DefaultParameterToken` | Marks beginning of default value |
| Expression Tokens | Serialized default value expression |
| `EndParmValueToken` | Marks end of default value |
| Next Parameter | Repeats for each optional parameter |

The decompiler ensures bytecode deserialization has occurred, seeks to the start of the bytecode stream, and iterates through tokens matching optional parameters. When a `DefaultParameterToken` is encountered, its contained expression is decompiled and appended to the parameter declaration as `= defaultValue`.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:293-314](), [src/Core/Tokens/FieldTokens.cs:102-122](), [src/ByteCodeDecompiler.cs:479-516]()

## Function Body Decompilation

### Local Variable Formatting

The `FormatLocals()` method (implemented in the base `UStruct` class) enumerates properties that are not parameters and formats them as local variable declarations. These appear at the beginning of the function body before any executable code.

```mermaid
flowchart LR
    EnumerateFields["EnumerateFields<UProperty>()"]
    FilterLocals["Filter: !IsParm()"]
    
    PreDecompile["PreDecompile()<br/>(metadata)"]
    Decompile["Decompile()<br/>(declaration)"]
    PostDecompile["PostDecompile()<br/>(post-semicolon)"]
    
    Output["local Type Name;"]
    
    EnumerateFields --> FilterLocals
    FilterLocals --> PreDecompile
    PreDecompile --> Decompile
    Decompile --> PostDecompile
    PostDecompile --> Output
```

**Diagram: Local Variable Formatting Process**

Local variables are formatted using the same property decompilation system as class members, but with the "local" prefix. The property decompilation includes three phases: pre-decompilation for metadata, main decompilation for the declaration, and post-decompilation for any additional formatting.

Sources: [src/Core/Classes/UStruct.cs:366-383]()

### Bytecode Decompilation Integration

The `DecompileScript()` method invokes the bytecode manager's decompilation process. The bytecode manager (`UByteCodeDecompiler`) converts serialized tokens into UnrealScript statements.

```mermaid
flowchart TD
    FormatCode["FormatCode()"]
    
    ByteCodeMgr["ByteCodeManager"]
    Deserialize["Deserialize()"]
    InitDecompile["InitDecompile()"]
    
    TokenLoop["Token Processing Loop"]
    DecompileToken["Token.Decompile()"]
    NestManager["NestManager<br/>(control flow)"]
    
    Output["Formatted Code"]
    
    FormatCode --> ByteCodeMgr
    ByteCodeMgr --> Deserialize
    Deserialize --> InitDecompile
    InitDecompile --> TokenLoop
    
    TokenLoop --> DecompileToken
    TokenLoop --> NestManager
    
    DecompileToken --> Output
    NestManager --> Output
```

**Diagram: Bytecode Decompilation Integration**

The bytecode decompilation process ensures all tokens are deserialized, initializes decompilation state (including label tables and nesting structures), and iterates through tokens to produce formatted output. The `NestManager` handles control flow structure reconstruction, inserting opening and closing braces at appropriate positions.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:328-362](), [src/ByteCodeDecompiler.cs:459-753]()

## Function Call Decompilation

### Call Token Types

Function calls within bytecode are represented by specialized token types that determine the dispatch mechanism:

| Token Type | Dispatch Method | Example Syntax |
|-----------|----------------|----------------|
| `FinalFunctionToken` | Direct non-virtual call | `Func()` or `super.Func()` |
| `VirtualFunctionToken` | Virtual dispatch by name | `Func()` |
| `GlobalFunctionToken` | Global function call | `global.Func()` |
| `DelegateFunctionToken` | Delegate invocation | `DelegateVar()` |
| `NativeFunctionToken` | Native/intrinsic function | `Abs()` |

Each token type handles operator functions specially, detecting pre-operator, post-operator, and infix operator types to produce correct syntax.

Sources: [src/Core/Tokens/FunctionTokens.cs:165-349]()

### Parameter Expression Decompilation

The `FunctionToken` base class provides methods for decompiling function parameters: `DecompileCall()` constructs the full call expression, while `DecompileParms()` iterates through parameter tokens until encountering `EndFunctionParmsToken`.

```mermaid
flowchart TD
    FunctionToken["FunctionToken"]
    
    DecompileCall["DecompileCall()"]
    DecompileParms["DecompileParms()"]
    
    ParamLoop["Parameter Token Loop"]
    EmptyParm["EmptyParmToken<br/>(skipped param)"]
    Expression["Expression Token"]
    EndParms["EndFunctionParmsToken"]
    
    Format["Format: arg1, arg2, arg3"]
    
    FunctionToken --> DecompileCall
    DecompileCall --> DecompileParms
    
    DecompileParms --> ParamLoop
    ParamLoop --> EmptyParm
    ParamLoop --> Expression
    ParamLoop --> EndParms
    
    EmptyParm --> Format
    Expression --> Format
```

**Diagram: Function Call Parameter Decompilation**

Parameter decompilation handles three cases: empty parameters (represented by `EmptyParmToken` for skipped optional arguments, decompiled as commas), normal expression parameters (arbitrary expression tokens), and the end-of-parameters marker. The system trims trailing commas and formats parameters with appropriate spacing.

Sources: [src/Core/Tokens/FunctionTokens.cs:20-163]()

### Super Call Resolution

`FinalFunctionToken` implements special logic for super calls, detecting when the called function matches the current function's name and resolving the super class chain to produce correct syntax like `super(BaseClass).FunctionName()`.

```mermaid
flowchart TD
    FinalFunction["FinalFunctionToken"]
    
    CheckName{"Function.Name ==<br/>Container.Name?"}
    CheckSuper{"Context.Super ==<br/>Function.Outer?"}
    
    SuperCall["super.Func()"]
    DeepSuper["super(BaseClass).Func()"]
    RecursiveCall["super(ThisClass).Func()"]
    NormalCall["Func()"]
    
    FinalFunction --> CheckName
    CheckName -->|Yes| CheckSuper
    CheckName -->|No| NormalCall
    
    CheckSuper -->|Yes| SuperCall
    CheckSuper -->|No Deep Call| DeepSuper
    CheckSuper -->|No Super| RecursiveCall
```

**Diagram: Super Call Detection and Formatting**

The super call detection algorithm compares the function being called against the current function's name and outer class. If the names match, it evaluates whether the call targets the immediate super class (simple `super` syntax) or a base class further up the hierarchy (qualified `super(BaseClass)` syntax).

Sources: [src/Core/Tokens/FunctionTokens.cs:196-229]()

## Error Handling

Function decompilation includes comprehensive error handling at multiple levels. The main decompilation method wraps the entire process in try-catch blocks, capturing exceptions and outputting commented error messages in the resulting UnrealScript.

Common error scenarios:

| Error Type | Cause | Output |
|-----------|-------|--------|
| Token deserialization failure | Malformed bytecode | Commented token info |
| Statement decompilation error | Unsupported token combination | `/* Statement decompilation error: ... */` |
| Nest structure mismatch | Control flow reconstruction failure | `/* !MISMATCHING REMOVE ... */` |
| Script exhaustion | Premature end of bytecode | Truncated output with error comment |

The error handling preserves as much decompiled content as possible while clearly marking problematic sections, allowing users to identify issues without losing all decompilation output.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:342-346](), [src/ByteCodeDecompiler.cs:568-587](), [src/ByteCodeDecompiler.cs:709-718]()

## Native Function Declaration

Functions marked with `FunctionFlag.Native` receive special comment headers that document the native implementation export signature. The format is:

```
// Export UClassName::execFunctionName(FFrame&, void* const)
```

This comment appears above the function declaration and references the C++ implementation that the UnrealScript compiler must bind to. The native token number may also be included in the function modifier line as `native(123)` when non-zero.

Sources: [src/Core/Classes/UFunctionDecompiler.cs:261-264](), [src/Core/Classes/UFunctionDecompiler.cs:74-77]()

---

# Page: Property Decompilation

# Property Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BinaryMetaData.cs](src/BinaryMetaData.cs)
- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UDefaultProperty.cs](src/Core/Classes/UDefaultProperty.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Classes/UObjectDecompiler.cs](src/Core/Classes/UObjectDecompiler.cs)
- [src/Engine/Classes/UPrimitiveComponent.cs](src/Engine/Classes/UPrimitiveComponent.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealTypes.cs](src/UnrealTypes.cs)

</details>



Property decompilation transforms serialized `UProperty` objects and their default values back into UnrealScript variable declarations and assignments. This page covers both the declaration syntax (e.g., `var() int MyVariable`) and the default value formatting (e.g., `MyVariable=123`).

For information about class-level decompilation that orchestrates property output, see [Class Decompilation](#4.1). For function parameter decompilation, see [Function Decompilation](#4.2).

---

## Overview

Property decompilation operates on two distinct levels:

1. **Declaration Decompilation**: Converts `UProperty` metadata into UnrealScript variable declarations with flags, type, name, and modifiers
2. **Value Decompilation**: Deserializes property tag data from default property blocks and formats values for output

The decompilation process must handle version-specific flag mappings, game-specific property types, and complex nested structures such as arrays and structs.

**Key Classes**:
- `UProperty` - Base property class with `Decompile()` for declarations [src/Core/Classes/Props/UPropertyDecompiler.cs:11-572]()
- `UDefaultProperty` - Handles value deserialization and formatting [src/Core/Classes/UDefaultProperty.cs:18-1001]()

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:1-574](), [src/Core/Classes/UDefaultProperty.cs:1-1001]()

---

## Property Declaration Decompilation

### Declaration Pipeline

```mermaid
flowchart TD
    Start["UProperty Instance"] --> PreDecomp["PreDecompile()"]
    PreDecomp --> FormatTooltip["FormatTooltipMetaData()"]
    FormatTooltip --> MainDecomp["Decompile()"]
    
    MainDecomp --> FormatFlags["FormatFlags()"]
    MainDecomp --> GetType["GetFriendlyType()"]
    MainDecomp --> GetName["Name"]
    MainDecomp --> FormatSize["FormatSize()"]
    MainDecomp --> DecompileEditor["DecompileEditorData()"]
    MainDecomp --> DecompileMeta["DecompileMeta()"]
    
    FormatFlags --> CheckParm{"Is Parameter?"}
    CheckParm -->|Yes| ParmFlags["Format parameter flags:<br/>const, coerce, optional, out, skip"]
    CheckParm -->|No| VarFlags["Format variable flags:<br/>access, native, const, config, etc."]
    
    FormatSize --> IsArray{"_IsArray?"}
    IsArray -->|Yes| ArrayDecl["[ArrayDim] or [EnumType]"]
    IsArray -->|No| NoArray[" "]
    
    ParmFlags --> Output["Output String"]
    VarFlags --> Output
    GetType --> Output
    GetName --> Output
    ArrayDecl --> Output
    NoArray --> Output
    DecompileEditor --> Output
    DecompileMeta --> Output
    
    Output --> PostDecomp["PostDecompile()"]
    PostDecomp --> Final["Final Declaration String"]
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:13-32]()

### Declaration Method Breakdown

The `UProperty.Decompile()` method constructs declarations by concatenating formatted components:

```
[flags] [type] [name][array_size][editor_data][metadata]
```

For example:
- `var() int MyValue` - Simple variable
- `const config float MaxHealth` - With flags
- `var() Vector Locations[10]` - Static array
- `optional out Actor TargetActor` - Function parameter

The method chain is:
1. `PreDecompile()` - Outputs tooltip metadata if present [src/Core/Classes/Props/UPropertyDecompiler.cs:14-17]()
2. `Decompile()` - Concatenates all declaration components [src/Core/Classes/Props/UPropertyDecompiler.cs:19-26]()
3. `PostDecompile()` - Extension point for subclass-specific output [src/Core/Classes/Props/UPropertyDecompiler.cs:29-32]()

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:14-32]()

---

## Property Flags Formatting

### Flag Processing Logic

The `FormatFlags()` method performs selective flag output based on context (function parameter vs. variable) and version:

```mermaid
graph TD
    Start["PropertyFlags (64-bit)"] --> CopyFlags["copyFlags = PropertyFlags"]
    CopyFlags --> CheckParam{"Is Parameter?<br/>(Outer is UFunction && Parm flag)"}
    
    CheckParam -->|Yes| ParamBranch["Parameter-Specific Flags"]
    CheckParam -->|No| VarBranch["Variable-Specific Flags"]
    
    ParamBranch --> PConst["const (UE3+)"]
    ParamBranch --> PCoerce["coerce"]
    ParamBranch --> POptional["optional"]
    ParamBranch --> POut["out"]
    ParamBranch --> PSkip["skip"]
    
    VarBranch --> VAccess["FormatAccess()<br/>private/protected"]
    VarBranch --> VPrivWrite["privatewrite"]
    VarBranch --> VProtWrite["protectedwrite"]
    VarBranch --> VRepNotify["repnotify"]
    VarBranch --> VNoClear["noclear"]
    VarBranch --> VNoImport["noimport"]
    VarBranch --> VDataBinding["databinding"]
    VarBranch --> VEditHide["edithide"]
    VarBranch --> VEditTextBox["edittextbox"]
    VarBranch --> VInterp["interp"]
    VarBranch --> VNonTrans["nontransactional"]
    VarBranch --> VDupTrans["duplicatetransient"]
    VarBranch --> VEditorOnly["editoronly"]
    VarBranch --> VCrossLevel["crosslevelpassive/active"]
    VarBranch --> VArchetype["archetype"]
    VarBranch --> VNotConsole["notforconsole"]
    VarBranch --> VRepRetry["repretry"]
    VarBranch --> VSerializeText["serializetext"]
    VarBranch --> VNative["native"]
    VarBranch --> VConst["const"]
    VarBranch --> VEditFixedSize["editfixedsize"]
    VarBranch --> VEditConstArray["editconstarray"]
    VarBranch --> VEditConst["editconst"]
    VarBranch --> VNoExport["noexport/export"]
    VarBranch --> VEditInline["editinline variants"]
    VarBranch --> VEdFindable["edfindable"]
    VarBranch --> VDeprecated["deprecated"]
    VarBranch --> VConfig["config/globalconfig"]
    VarBranch --> VLocalized["localized"]
    VarBranch --> VTransient["transient"]
    VarBranch --> VTravel["travel"]
    VarBranch --> VInput["input"]
    
    PConst --> Mask["Mask off handled flags"]
    PCoerce --> Mask
    POptional --> Mask
    POut --> Mask
    PSkip --> Mask
    
    VAccess --> Mask
    VPrivWrite --> Mask
    VProtWrite --> Mask
    VRepNotify --> Mask
    VNoClear --> Mask
    VNoImport --> Mask
    VDataBinding --> Mask
    VEditHide --> Mask
    VEditTextBox --> Mask
    VInterp --> Mask
    VNonTrans --> Mask
    VDupTrans --> Mask
    VEditorOnly --> Mask
    VCrossLevel --> Mask
    VArchetype --> Mask
    VNotConsole --> Mask
    VRepRetry --> Mask
    VSerializeText --> Mask
    VNative --> Mask
    VConst --> Mask
    VEditFixedSize --> Mask
    VEditConstArray --> Mask
    VEditConst --> Mask
    VNoExport --> Mask
    VEditInline --> Mask
    VEdFindable --> Mask
    VDeprecated --> Mask
    VConfig --> Mask
    VLocalized --> Mask
    VTransient --> Mask
    VTravel --> Mask
    VInput --> Mask
    
    Mask --> Remaining{"copyFlags != 0?"}
    Remaining -->|Yes| UnhandledComment["Output /*hex flags*/ comment"]
    Remaining -->|No| Output["Output formatted string"]
    UnhandledComment --> Output
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:80-571]()

### Flag Categories and Output

| Category | Flags | Output Example | Context |
|----------|-------|----------------|---------|
| **Access** | `Protected`, `Private` | `protected`, `private` | Variables only |
| **Write Access** | `PrivateWrite`, `ProtectedWrite` | `privatewrite`, `protectedwrite` | Variables only |
| **Parameter Modifiers** | `Const`, `Coerce`, `Optional`, `Out`, `Skip` | `optional out Actor Target` | Function parameters |
| **Storage** | `Transient`, `Config`, `GlobalConfig`, `Localized` | `config float`, `transient Object` | Variables only |
| **Editor** | `EditConst`, `EditInline`, `EditHide`, `EditTextBox` | `editconst int`, `editinline Object` | Variables only |
| **Replication** | `RepNotify`, `RepRetry` | `repnotify Vector` | Variables only |
| **Metadata** | `Deprecated`, `EditorOnly`, `NotForConsole` | `deprecated string`, `editoronly Texture` | Variables only |
| **Initialization** | `AlwaysInit` (Init), `CtorLink`, `NoClear` | `init array<int>`, `noclear Object` | Variables only |
| **Export** | `NoExport`, `ExportObject`, `NoImport` | `export Object`, `noimport` | Variables only |

**Special Cases**:
- `Automated` (UE2.5): Implies `EditInlineUse`, `EditInlineNotify`, `EditInline`, `NoExport`, `ExportObject` [src/Core/Classes/Props/UPropertyDecompiler.cs:369-378]()
- `DuplicateTransient`: Implies `Export`, `EditInline` [src/Core/Classes/Props/UPropertyDecompiler.cs:254-260]()
- Local variables (function-scope properties) never output any flags [src/Core/Classes/Props/UPropertyDecompiler.cs:560-565]()

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:62-571]()

### Version-Dependent Flag Mapping

Flag bits vary across engine versions. The `UnrealFlags<PropertyFlag>` system maps version-agnostic enum values to actual bit positions:

```mermaid
graph LR
    Enum["PropertyFlag enum<br/>(version-agnostic)"] --> FlagsMap["PropertyFlags[int flagIndex]<br/>Mapped bit positions"]
    FlagsMap --> RawValue["_RawValue (64-bit)<br/>Actual serialized flags"]
    
    RawValue --> HasFlag["HasFlag(PropertyFlag)"]
    HasFlag --> Check["(_RawValue & flag) != 0"]
```

The mapping is configured by `EngineBranch` implementations during package initialization:
- `DefaultEngineBranch.SetupEnumPropertyFlags()` [src/Branch/DefaultEngineBranch.cs:243-363]()
- Game-specific branches may override flag positions (e.g., DNF, AHIT, Gigantic)

Sources: [src/UnrealFlags.cs:9-215](), [src/Branch/DefaultEngineBranch.cs:243-363]()

---

## Array Size and Metadata

### Static Array Formatting

Properties with `ArrayDim > 1` output array size declarations:

```
GetFriendlyType() Name[ArrayDim]
```

If `ArrayEnum` is set, the enum type is used instead of a numeric literal:
```
GetFriendlyType() Name[EnumType]
```

[src/Core/Classes/Props/UPropertyDecompiler.cs:49-60]()

### Editor Data Decompilation

The `EditorDataText` field contains newline-delimited metadata strings that are formatted as space-separated literals:

```
var() int MyValue <option1> <option2>
```

For DNF (Duke Nukem Forever), a special syntax is used:
```
var() int MyValue ?(<option1> <option2>)
```

[src/Core/Classes/Props/UPropertyDecompiler.cs:35-47]()

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:35-60]()

---

## Property Value Decompilation

### Value Deserialization Architecture

```mermaid
flowchart TD
    Start["UDefaultProperty"] --> Deserialize["Deserialize()"]
    Deserialize --> DeserTag["DeserializeNextTag()"]
    
    DeserTag --> VersionCheck{"Package Version"}
    VersionCheck -->|"< RefactoredTags"| TagUE1["DeserializeTagUE1()"]
    VersionCheck -->|">= UE3"| TagUE3["DeserializeTagUE3()"]
    
    TagUE1 --> ReadName1["ReadNameReference()"]
    TagUE1 --> ReadInfo["Read info byte"]
    ReadInfo --> ParseInfo["Parse type (4 bits)<br/>Parse size (3 bits)<br/>Parse array flag (1 bit)"]
    ParseInfo --> TypeData1["Read type-specific data<br/>(StructName, EnumName)"]
    
    TagUE3 --> ReadName2["ReadNameReference()"]
    TagUE3 --> ReadTypeName["ReadName() for type string"]
    TagUE3 --> ReadSize["ReadInt32() size"]
    TagUE3 --> ReadArrayIdx["ReadInt32() array index"]
    TagUE3 --> TypeData2["DeserializeTypeDataUE3()"]
    
    TypeData1 --> Position["Store _PropertyValuePosition"]
    TypeData2 --> Position
    Position --> Skip["Skip Size bytes"]
    
    Skip --> Decompile["Decompile()"]
    Decompile --> LoadBuffer["_Container.LoadBuffer()"]
    LoadBuffer --> Seek["Seek to _PropertyValuePosition"]
    Seek --> DeserValue["DeserializeValue()"]
    
    DeserValue --> TypeSwitch{"Property Type"}
    
    TypeSwitch -->|BoolProperty| DeserBool["Read byte or use BoolValue"]
    TypeSwitch -->|IntProperty| DeserInt["ReadInt32()"]
    TypeSwitch -->|FloatProperty| DeserFloat["ReadFloat()"]
    TypeSwitch -->|StrProperty| DeserStr["ReadString()"]
    TypeSwitch -->|NameProperty| DeserName["ReadNameReference()"]
    TypeSwitch -->|ByteProperty| DeserByte["ReadByte() or ReadName() for enum"]
    TypeSwitch -->|ObjectProperty| DeserObj["ReadObject() + inline handling"]
    TypeSwitch -->|StructProperty| DeserStruct["Recursive tag deserialization<br/>or binary struct value"]
    TypeSwitch -->|ArrayProperty| DeserArray["Read count + elements"]
    TypeSwitch -->|DelegateProperty| DeserDelegate["ReadObject() + ReadName()"]
    
    DeserBool --> Format["PropertyDisplay.FormatLiteral()"]
    DeserInt --> Format
    DeserFloat --> Format
    DeserStr --> Format
    DeserName --> Format
    DeserByte --> Format
    DeserObj --> FormatObj["Handle inline objects<br/>or PropertyDisplay.FormatLiteral()"]
    DeserStruct --> FormatStruct["Format as (name=value,...)"]
    DeserArray --> FormatArray["Recursive deserialization"]
    DeserDelegate --> FormatDelegate["Owner.FunctionName"]
    
    FormatObj --> Output["Final Value String"]
    Format --> Output
    FormatStruct --> Output
    FormatArray --> Output
    FormatDelegate --> Output
    
    Output --> Append["Append name if needed:<br/>Name=Value or Name[Index]=Value"]
```

Sources: [src/Core/Classes/UDefaultProperty.cs:298-603]()

### Property Tag Format

**UE1/UE2 Tag Structure**:
```
UName Name
byte  Info       // [Type:4bits][Size:3bits][ArrayIndex:1bit]
...   TypeData   // Optional (StructName for structs, etc.)
int   Size       // Packed based on Size bits
int   ArrayIndex // Optional, packed if ArrayIndex bit set
```

**UE3+ Tag Structure**:
```
UName Name       // "None" terminates list
Name  TypeName   // e.g. "IntProperty"
int   Size
int   ArrayIndex
...   TypeData   // Type-specific (StructName, EnumName, BoolValue)
```

[src/Core/Classes/UDefaultProperty.cs:315-586]()

Sources: [src/Core/Classes/UDefaultProperty.cs:298-586]()

### Property Type Value Formatting

| Type | Deserialization | Format Example |
|------|----------------|----------------|
| `BoolProperty` | `ReadByte() > 0` or tag `BoolValue` | `true`, `false` |
| `IntProperty` | `ReadInt32()` | `123` |
| `FloatProperty` | `ReadFloat()` | `3.14` |
| `StrProperty` | `ReadString()` | `"Hello World"` |
| `NameProperty` | `ReadNameReference()` | `"MyName"` |
| `ByteProperty` | `ReadByte()` or `ReadName()` for enum | `5` or `EnumType.EnumValue` |
| `ObjectProperty` | `ReadObject()` | `none`, `Package.Object`, or inline object |
| `StructProperty` | Recursive tags or binary | `(X=1.0,Y=2.0,Z=3.0)` |
| `ArrayProperty` | `ReadIndex()` count + elements | `(element1,element2,...)` |
| `DelegateProperty` | `ReadObject()` + `ReadName()` | `Owner.FunctionName` |
| `ClassProperty` | `ReadObject<UClass>()` | `class'Package.ClassName'` |
| `InterfaceProperty` | `ReadObject()` | `Package.Interface` |
| `ComponentProperty` | `ReadObject()` | Same as `ObjectProperty` |

[src/Core/Classes/UDefaultProperty.cs:605-1001]()

Sources: [src/Core/Classes/UDefaultProperty.cs:642-865]()

### Struct Value Deserialization

Structs can serialize using two methods:

**1. Tag-Based (Non-Atomic)**:
Recursively deserialize property tags until terminator, format as:
```
(Name1=Value1,Name2=Value2,...)
```

**2. Binary (Atomic/Immutable)**:
Use `UStructProperty.PropertyValueSerializer` to deserialize hardcoded struct types:
- `Vector`: `(X=%f,Y=%f,Z=%f)`
- `Rotator`: `(Pitch=%d,Yaw=%d,Roll=%d)`
- `Color`: `(R=%d,G=%d,B=%d,A=%d)`
- `LinearColor`: `(R=%f,G=%f,B=%f,A=%f)`
- `Guid`: `(A=%d,B=%d,C=%d,D=%d)`
- And many others

The choice depends on:
- Package version (binary structs require `>= FastSerializeStructs`)
- Struct flags (`Atomic`, `Immutable`, `AtomicWhenCooked`, `ImmutableWhenCooked`)
- Struct name matching known binary types

[src/Core/Classes/UDefaultProperty.cs:867-925]()

Sources: [src/Core/Classes/UDefaultProperty.cs:867-925]()

### Array Value Deserialization

Arrays deserialize element count followed by elements:

```
int arraySize = ReadIndex()
```

The element type is determined by:
1. `InnerTypeName` from tag (if available)
2. Associated `UArrayProperty.InnerProperty.Type`
3. Fallback to `UnrealConfig.VariableTypes` lookup
4. Hardcoded logic for specific contexts (e.g., `Points` in `InterpCurve` structs)

Each element is recursively deserialized using `TryDeserializeDefaultPropertyValue()` with the determined type.

[src/Core/Classes/UDefaultProperty.cs:927-1001]()

**Special Array Handling**:
- Replace first element name with `%ARRAYNAME%` marker for inline objects [src/Core/Classes/UDefaultProperty.cs:809-810]()
- Static arrays may have multiple tags with incrementing `ArrayIndex` values

Sources: [src/Core/Classes/UDefaultProperty.cs:927-1001]()

---

## Inline Object Decompilation

### Inline Object Detection and Formatting

When a property references an object whose `Outer` is the same as the property's container, it may be an inlined sub-object:

```mermaid
graph TD
    ReadObj["ReadObject() returns constantObject"] --> CheckOuter{"constantObject.Outer<br/>== _Container?"}
    CheckOuter -->|No| FormatRef["PropertyDisplay.FormatLiteral()<br/>Package.Object"]
    CheckOuter -->|Yes| CheckPending{"Already in<br/>s_inlinedSubObjects?"}
    CheckPending -->|Yes| CheckInlined{"Is marked<br/>as inlined?"}
    CheckInlined -->|Yes| ShortName["Use short name:<br/>constantObject.Name"]
    CheckInlined -->|No| PendingInline["To be inlined later"]
    CheckPending -->|No| ShouldInline["Mark for inlining"]
    
    ShouldInline --> CheckStruct{"Within Struct?"}
    CheckStruct -->|Yes| DelayInline["Defer inlining:<br/>Name=ObjectName"]
    CheckStruct -->|No| ImmediateInline["Immediate inline:<br/>begin object...end object"]
    
    ImmediateInline --> LoadObj["constantObject.Load()"]
    LoadObj --> DecompObj["constantObject.Decompile()"]
    DecompObj --> CheckArray{"Within Array?"}
    CheckArray -->|Yes| ArrayMarker["Append %ARRAYNAME%=Name<br/>Set DoNotAppendName flag"]
    CheckArray -->|No| NormalAppend["Append Name=ObjectName"]
    
    ArrayMarker --> Output["Final output string"]
    NormalAppend --> Output
    DelayInline --> Output
    PendingInline --> Output
    ShortName --> Output
    FormatRef --> Output
```

The global state `UDecompilingState.s_inlinedSubObjects` tracks which objects have been inlined to avoid duplicates.

Sources: [src/Core/Classes/UDefaultProperty.cs:786-833]()

### Inline Object Output Format

**Immediate Inline (Top-Level Property)**:
```
begin object name="SubObjectName" class=Package.ClassName
    Property1=Value1
    Property2=Value2
end object
ObjectPropertyName=SubObjectName
```

**Deferred Inline (Within Struct)**:
```
(PropertyName=SubObjectName,OtherProperty=Value)
// Object will be inlined later in DecompileProperties()
```

**Array Inline**:
```
begin object name="Element0" class=Package.ClassName
    ...
end object
%ARRAYNAME%=Element0
```

The `%ARRAYNAME%` marker is a placeholder replaced by the actual array property name during class decompilation.

Sources: [src/Core/Classes/UDefaultProperty.cs:786-833](), [src/Core/Classes/UObjectDecompiler.cs:100-114]()

---

## Game-Specific Property Types

### Custom Property Types

Certain games introduce custom property types with specialized deserialization:

| Game | Property Type | Serialization | Format |
|------|--------------|---------------|---------|
| Mass Effect | `StringRefProperty` | `int index` | Literal integer |
| Mass Effect | `BioMask4Property` | `byte value` | Literal byte |
| Bioshock | `QwordProperty` | `long value` | Literal 64-bit integer |
| Bioshock | `XWeakReferenceProperty` | Complex (4 names + byte) | Comment with raw data |
| Gigantic | `JsonRefProperty` | `UName` + `UObject` | `JsonRef<ClassName>'Name'` |
| Borderlands 2/Battleborn | `ByteAttributeProperty` | Custom attribute struct | Game-specific |
| Borderlands 2/Battleborn | `FloatAttributeProperty` | Custom attribute struct | Game-specific |
| Borderlands 2/Battleborn | `IntAttributeProperty` | Custom attribute struct | Game-specific |
| Batman | `GuidProperty` | 16 bytes (Guid struct) | `(A=%d,B=%d,C=%d,D=%d)` |

These types are conditionally compiled with preprocessor directives (e.g., `#if MASS_EFFECT`) and registered in game-specific engine branches.

Sources: [src/Core/Classes/UDefaultProperty.cs:677-733]()

### Batman Offset-Based Tags

Batman Arkham games (RSS generation, LicenseeVersion > 21) use a special property tag format where simple types are referenced by memory offset instead of name:

```
Type   = ReadInt16()  // PropertyType enum
Offset = ReadUInt16() // Memory offset in struct
```

For types like `StrProperty`, `IntProperty`, `FloatProperty`, etc., the property name is synthesized as:
```
Name = new UName($"self[0x{offset:X3}]")
```

This allows displaying property values without requiring complete class definitions.

[src/Core/Classes/UDefaultProperty.cs:414-508]()

Sources: [src/Core/Classes/UDefaultProperty.cs:414-508]()

---

## Default Property Output Context

### Integration with Class Decompilation

Properties appear in two contexts within class decompilation:

**1. Variable Declarations** (in class body):
```unrealscript
class MyClass extends ParentClass;

var() int Health;
var config float Speed;
```

Generated by `UClass.FormatProperties()` which iterates properties and calls `UProperty.Decompile()`.

**2. DefaultProperties Block**:
```unrealscript
defaultproperties
{
    Health=100
    Speed=5.5
}
```

Generated by `UStruct.FormatDefaultProperties()` which iterates `Properties` (list of `UDefaultProperty`) and calls `UDefaultProperty.Decompile()`.

[src/Core/Classes/UClassDecompiler.cs:66-80]()

Sources: [src/Core/Classes/UClassDecompiler.cs:66-80]()

### Property Decompilation Call Chain

```mermaid
sequenceDiagram
    participant CD as UClass.Decompile()
    participant FP as FormatProperties()
    participant PD as UProperty.Decompile()
    participant FDP as FormatDefaultProperties()
    participant DP as UDefaultProperty.Decompile()
    participant DV as DeserializeValue()
    
    CD->>FP: Format variable declarations
    FP->>PD: For each property
    PD->>PD: FormatFlags() + GetFriendlyType()
    PD->>PD: + Name + FormatSize()
    PD-->>FP: "var() int MyValue"
    FP-->>CD: All declarations
    
    CD->>FDP: Format default values
    FDP->>DP: For each UDefaultProperty
    DP->>DV: Deserialize value
    DV->>DV: TryDeserializeDefaultPropertyValue()
    DV-->>DP: "123"
    DP-->>FDP: "MyValue=123"
    FDP-->>CD: All assignments
    
    CD-->>CD: Complete class text
```

Sources: [src/Core/Classes/UClassDecompiler.cs:66-80](), [src/Core/Classes/Props/UPropertyDecompiler.cs:19-26](), [src/Core/Classes/UDefaultProperty.cs:66-109]()

---

# Page: Bytecode Token System

# Bytecode Token System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



## Purpose and Scope

The Bytecode Token System is the core mechanism for representing and decompiling UnrealScript bytecode within UELib. This system converts raw byte-code opcodes into structured token objects that can be traversed and decompiled back into human-readable UnrealScript source code. Each token represents a single bytecode instruction or expression element, such as a variable reference, function call, or control flow operation.

For information about how bytecode is initially deserialized from package files, see [Bytecode Deserialization](#3.4). For details on how control flow structures are reconstructed during decompilation, see [Nest Manager and Control Flow](#4.5). For comprehensive API documentation of all token types, see [Token Reference](#8.4).

**Sources**: [src/ByteCodeDecompiler.cs:1-237](), [README.md:9-12]()

---

## Token Architecture Overview

```mermaid
graph TB
    subgraph "Token Base Infrastructure"
        Token["Token (Abstract Base)<br/>Position, Size, OpCode<br/>Deserialize(), Decompile()"]
        IUnrealDecompilable["IUnrealDecompilable<br/>Interface"]
        IUnrealDeserializable["IUnrealDeserializableClass<br/>Interface"]
    end
    
    subgraph "Token Categories"
        FieldTokens["Field Tokens<br/>LocalVariableToken<br/>InstanceVariableToken<br/>DefaultVariableToken"]
        FunctionTokens["Function Tokens<br/>FinalFunctionToken<br/>VirtualFunctionToken<br/>NativeFunctionToken"]
        JumpTokens["Jump Tokens<br/>JumpToken<br/>JumpIfNotToken<br/>ReturnToken"]
        CastTokens["Cast Tokens<br/>PrimitiveCastToken<br/>DynamicCastToken<br/>MetaCastToken"]
        ContextTokens["Context Tokens<br/>ContextToken<br/>ClassContextToken<br/>StructMemberToken"]
        OtherTokens["Other Tokens<br/>AssertToken<br/>SwitchToken<br/>IteratorToken"]
    end
    
    subgraph "Token Factory"
        TokenFactory["TokenFactory<br/>CreateToken(opcode)<br/>CreateNativeToken(index)"]
        ExprTokenAttr["ExprTokenAttribute<br/>Maps opcode to type"]
        ExprTokenEnum["ExprToken Enum<br/>~140 token types"]
    end
    
    subgraph "Decompiler Context"
        UByteCodeDecompiler["UByteCodeDecompiler<br/>DeserializedTokens<br/>CurrentTokenIndex<br/>Deserialize(), Decompile()"]
        UStruct["UStruct<br/>ByteCodeManager<br/>ScriptOffset, ByteScriptSize"]
    end
    
    Token --> IUnrealDecompilable
    Token --> IUnrealDeserializable
    
    FieldTokens --> Token
    FunctionTokens --> Token
    JumpTokens --> Token
    CastTokens --> Token
    ContextTokens --> Token
    OtherTokens --> Token
    
    TokenFactory --> ExprTokenAttr
    TokenFactory --> ExprTokenEnum
    
    UByteCodeDecompiler --> TokenFactory
    UByteCodeDecompiler --> Token
    UStruct --> UByteCodeDecompiler
```

**Sources**: [src/Core/Tokens/Token.cs:1-212](), [src/ByteCodeDecompiler.cs:19-53](), [src/Core/Classes/UStruct.cs:70-71]()

---

## Token Base Class Structure

All tokens inherit from the abstract `Token` class, which provides the fundamental structure for bytecode representation:

| Property | Type | Description |
|----------|------|-------------|
| `OpCode` | `byte` | The raw serialized byte-code value for this token (e.g., 0x36 for StructMember in UE2) |
| `Position` | `int` | The read position in memory relative to `UStruct.ScriptOffset` |
| `StoragePosition` | `int` | The position within the serialized bytecode stream |
| `Size` | `short` | The total size in memory, inclusive of child tokens |
| `StorageSize` | `short` | The serialized size in the bytecode stream |
| `Decompiler` | `UByteCodeDecompiler` | Reference to the parent decompiler instance |

### Token Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: TokenFactory.CreateToken(opcode)
    Created --> Deserializing: Token.Deserialize(stream)
    Deserializing --> ChildDeserialization: DeserializeNext() for child tokens
    ChildDeserialization --> PostProcessing: Token.PostDeserialized()
    PostProcessing --> Deserialized: Size/Position calculated
    Deserialized --> Decompiling: Token.Decompile()
    Decompiling --> ChildDecompilation: DecompileNext() for child tokens
    ChildDecompilation --> Complete: Returns string output
    Complete --> [*]
```

**Sources**: [src/Core/Tokens/Token.cs:13-50](), [src/ByteCodeDecompiler.cs:220-236]()

---

## Token Factory System

The `TokenFactory` class is responsible for mapping raw bytecode opcodes to concrete token type instances. This mapping is game-specific and can be customized through the EngineBranch system.

### Opcode Resolution Process

```mermaid
flowchart TD
    Start["Read byte opcode from stream"] --> CheckExtended{"opcode < ExtendedNative?<br/>(typically 0x60)"}
    CheckExtended -->|Yes| StandardToken["CreateToken&lt;Token&gt;(opcode)"]
    CheckExtended -->|No| CheckNative{"opcode >= FirstNative?<br/>(typically 0x70)"}
    
    CheckNative -->|Yes| SingleByteNative["Single-byte native<br/>CreateNativeToken(opcode)"]
    CheckNative -->|No| ExtendedNative["Read second byte<br/>nativeIndex = ((opcode - 0x60) << 8) | nextByte"]
    
    ExtendedNative --> TwoByteNative["Two-byte native<br/>CreateNativeToken(nativeIndex)"]
    
    StandardToken --> LookupType["Lookup token type<br/>from ExprTokenAttribute"]
    SingleByteNative --> LookupNative["Lookup native function<br/>from NativeTable"]
    TwoByteNative --> LookupNative
    
    LookupType --> Instantiate["Instantiate token<br/>Set OpCode property"]
    LookupNative --> Instantiate
    
    Instantiate --> Return["Return Token instance"]
```

**Sources**: [src/ByteCodeDecompiler.cs:201-218](), [src/UnrealPackage.cs:422-425]()

### ExprToken Attribute Mapping

Each token class is decorated with an `ExprTokenAttribute` that defines which opcode(s) it represents:

```csharp
[ExprToken(ExprToken.LocalVariable)]
public class LocalVariableToken : FieldToken { }

[ExprToken(ExprToken.FinalFunction)]
public class FinalFunctionToken : FunctionToken { }
```

The `ExprToken` enum defines approximately 140 different token types, ranging from `LocalVariable` (0x00) to game-specific extensions beyond `MaxNative` (0x1000).

**Sources**: [src/UnrealTokens.cs:1-450](), [src/ObjectModel/Annotations/ExprTokenAttribute.cs]()

---

## Token Categories and Types

### Field Tokens

Field tokens represent references to variables, parameters, and properties:

| Token Class | ExprToken | Description |
|-------------|-----------|-------------|
| `LocalVariableToken` | `LocalVariable` | Reference to a local variable declared in a function |
| `InstanceVariableToken` | `InstanceVariable` | Reference to a class property (equivalent to `self.Field`) |
| `DefaultVariableToken` | `DefaultVariable` | Reference to a class default value (`default.Property`) |
| `StateVariableToken` | `StateVariable` | Reference to a variable declared in a state |
| `OutVariableToken` | `OutVariable` | Reference to an output parameter |
| `BoolVariableToken` | `BoolVariable` | Boolean variable reference (may involve implicit casting) |
| `DelegatePropertyToken` | `DelegateProperty` | Reference to a delegate property |

All field tokens inherit from `FieldToken`, which deserializes a `UObject` reference and decompiles to the object's name. The `LastField` static property tracks the most recently decompiled field for context-sensitive operations.

**Sources**: [src/Core/Tokens/FieldTokens.cs:1-151]()

---

### Function Tokens

Function tokens represent callable operations including user-defined functions, native functions, and operators:

```mermaid
graph TB
    subgraph "Function Token Hierarchy"
        FunctionToken["FunctionToken (Abstract)<br/>DeserializeCall()<br/>DecompileOperator()<br/>DecompileParms()"]
        
        FinalFunctionToken["FinalFunctionToken<br/>UFunction Function<br/>Calls to non-virtual functions"]
        VirtualFunctionToken["VirtualFunctionToken<br/>UName FunctionName<br/>Calls to virtual functions"]
        GlobalFunctionToken["GlobalFunctionToken<br/>UName FunctionName<br/>Calls to global functions"]
        DelegateFunctionToken["DelegateFunctionToken<br/>Calls to delegate functions"]
        NativeFunctionToken["NativeFunctionToken<br/>NativeTableItem NativeItem<br/>Calls to engine natives"]
    end
    
    FunctionToken --> FinalFunctionToken
    FunctionToken --> VirtualFunctionToken
    FunctionToken --> GlobalFunctionToken
    FunctionToken --> DelegateFunctionToken
    FunctionToken --> NativeFunctionToken
    
    FinalFunctionToken --> OperatorSupport["Supports operator syntax<br/>IsPost(), IsPre(), IsOperator()"]
    NativeFunctionToken --> OperatorSupport
```

Function tokens serialize their parameters as a sequence of expression tokens terminated by `EndFunctionParmsToken`. The decompiler reconstructs the parameter list by collecting tokens until the terminator is encountered.

**Operator Decompilation**: When a function token represents an operator (checked via `UFunction.IsOperator()` or `NativeTableItem.Type == FunctionType.Operator`), special decompilation logic formats it as an infix, prefix, or postfix operator rather than a function call:
- Pre-operator: `++operand`
- Post-operator: `operand++`
- Infix operator: `operand1 + operand2`

**Sources**: [src/Core/Tokens/FunctionTokens.cs:1-456]()

---

### Jump Tokens

Jump tokens control program flow through conditional and unconditional branching:

| Token Class | ExprToken | Description | Typical Decompilation |
|-------------|-----------|-------------|----------------------|
| `JumpToken` | `Jump` | Unconditional jump to offset | `break`, `continue`, `goto`, or eliminated |
| `JumpIfNotToken` | `JumpIfNot` | Conditional jump if false | Part of `if` statement |
| `ReturnToken` | `Return` | Return from function with value | `return expression;` |
| `ReturnNothingToken` | `ReturnNothing` | Return without value | `return;` |
| `GotoLabelToken` | `GotoLabel` | Jump to named label | `goto 'labelName';` |
| `SwitchToken` | `Switch` | Multi-way branch | `switch (expression)` |
| `CaseToken` | `Case` | Switch case branch | `case value:` |

**Jump Offset Resolution**: Jump tokens serialize a `CodeOffset` (2 bytes in UE1-3, 4 bytes in UE4) that points to the target position in the bytecode stream. The decompiler uses pattern matching to determine whether a jump represents a `break`, `continue`, `goto`, or should be eliminated as part of control flow reconstruction.

**Sources**: [src/Core/Tokens/JumpTokens.cs:1-356]()

---

### Cast Tokens

Cast tokens perform type conversions between primitive and complex types:

```mermaid
graph LR
    PrimitiveCast["PrimitiveCastToken<br/>CastToken CastOpCode"]
    DynamicCast["DynamicCastToken<br/>UClass CastClass"]
    MetaCast["MetaCastToken<br/>UClass CastClass"]
    
    PrimitiveCast --> CastTypes["56 primitive cast types<br/>IntToFloat, ByteToBool,<br/>StringToVector, etc."]
    DynamicCast --> RuntimeCast["Runtime class check<br/>Class&lt;Type&gt;(expr)"]
    MetaCast --> MetaCastOp["Metaclass cast<br/>&lt;Class&gt;(expr)"]
```

**Cast Token Enum**: The `CastToken` enum defines 56 primitive conversion types (e.g., `IntToFloat`, `ByteToString`, `VectorToRotator`). The decompiler suppresses certain implicit casts (e.g., `IntToFloat`, `InterfaceToObject`) while explicitly showing others.

**Game-Specific Cast Extensions**: Some games add custom cast types beyond the standard set. For example:
- Mass Effect: `StringRefToInt` (0x5B), `IntToStringRef` (0x5D)
- Sudden Attack 2: `Int64ToString` (0x61), `IntToInt64` (0x62)

**Sources**: [src/Core/Tokens/CastTokens.cs:1-300]()

---

### Context Tokens

Context tokens represent member access operations on objects, structs, and classes:

| Token Class | ExprToken | Description | Decompilation Pattern |
|-------------|-----------|-------------|----------------------|
| `ContextToken` | `Context` | Member access | `object.member` |
| `ClassContextToken` | `ClassContext` | Static class member | `Class'Type'.static.member` |
| `InterfaceContextToken` | `InterfaceContext` | Interface member access | `object.member` (transparent) |
| `StructMemberToken` | `StructMember` | Struct field access | `struct.field` |

**ContextToken Structure**:
- Serializes a "skip size" (2 bytes) for VM optimization
- Optionally serializes the property reference (UE3 v588+)
- Serializes property type byte (changed from byte to ushort after v512)
- Deserializes two child tokens: object expression and member expression

**StructMemberToken Structure**:
- Serializes property reference
- Serializes struct type reference (added in v475)
- Serializes `IsCopy` flag (v490+)
- Serializes `IsModification` flag (v673+)

**Sources**: [src/Core/Tokens/ContextTokens.cs:1-174]()

---

### Other Token Types

Additional token categories handle specialized bytecode constructs:

**Control Flow Tokens**:
- `IteratorToken`: Represents `foreach` loop initialization
- `IteratorNextToken`: Continue to next iteration
- `IteratorPopToken`: Break from loop
- `StopToken`: Terminate state execution

**Value Tokens**:
- `NothingToken`: Skipped optional parameter
- `EmptyDelegateToken`: Empty delegate reference
- `NoObjectToken`: Null object reference
- `EndOfScriptToken`: Marks end of bytecode

**Debugging Tokens**:
- `DebugInfoToken`: Line number and debug context (version 100 format)
- `LineNumberToken`: Simple line number marker

**Complex Operations**:
- `NewToken`: Object instantiation with optional template
- `AssertToken`: Runtime assertion with optional debug flag
- `BeginFunctionToken`: Function prologue with stack frame info

**Sources**: [src/Core/Tokens/OtherTokens.cs:1-383]()

---

## Token Deserialization Process

```mermaid
sequenceDiagram
    participant UStruct
    participant UByteCodeDecompiler
    participant Stream as UPackageStream
    participant TokenFactory
    participant Token
    
    UStruct->>UByteCodeDecompiler: Deserialize()
    UByteCodeDecompiler->>UByteCodeDecompiler: Initialize (CurrentTokenIndex = -1)
    
    loop While ScriptPosition < ByteScriptSize
        UByteCodeDecompiler->>Stream: ReadByte() [opcode]
        UByteCodeDecompiler->>UByteCodeDecompiler: AlignSize(1)
        
        alt opcode < ExtendedNative
            UByteCodeDecompiler->>TokenFactory: CreateToken<Token>(opcode)
        else opcode >= FirstNative
            UByteCodeDecompiler->>TokenFactory: CreateNativeToken(opcode)
        else Extended Native
            UByteCodeDecompiler->>Stream: ReadByte() [extension]
            UByteCodeDecompiler->>TokenFactory: CreateNativeToken(nativeIndex)
        end
        
        TokenFactory-->>UByteCodeDecompiler: Token instance
        
        UByteCodeDecompiler->>Token: Set Position, StoragePosition, OpCode
        UByteCodeDecompiler->>Token: Deserialize(stream)
        
        Token->>Token: Read token-specific data
        
        opt Has child tokens
            Token->>UByteCodeDecompiler: DeserializeNext()
            UByteCodeDecompiler->>UByteCodeDecompiler: Recursive deserialization
        end
        
        Token-->>UByteCodeDecompiler: Deserialization complete
        
        UByteCodeDecompiler->>Token: Calculate Size, StorageSize
        UByteCodeDecompiler->>Token: PostDeserialized()
        UByteCodeDecompiler->>UByteCodeDecompiler: Add to DeserializedTokens
    end
```

### Memory Alignment

The decompiler tracks two separate position counters:
1. **ScriptPosition**: In-memory position accounting for platform-specific size differences
2. **Stream.Position**: Actual file offset in the serialized bytecode

Memory alignment methods ensure accurate position tracking:

| Method | Size | Description |
|--------|------|-------------|
| `AlignSize(int)` | Variable | Advances `ScriptPosition` by specified byte count |
| `AlignNameSize()` | 4 or 8 bytes | Aligns for `FName` structure (index + optional number) |
| `AlignObjectSize()` | 4 or 8 bytes | Aligns for object pointer (32-bit or 64-bit from v587) |

**Version-Specific Size Adjustments**:
- `_NameMemorySize`: 4 bytes (UE1/2), 8 bytes (UE3 v343+)
- `_ObjectMemorySize`: 4 bytes (32-bit), 8 bytes (64-bit from v587, even on 32-bit builds)

**Sources**: [src/ByteCodeDecompiler.cs:54-236](), [src/ByteCodeDecompiler.cs:72-114]()

---

## Token Decompilation Process

```mermaid
flowchart TD
    Start["InitDecompile()"] --> ResetState["Reset state:<br/>CurrentTokenIndex = -1<br/>Clear nest chain<br/>Clear labels"]
    
    ResetState --> MainLoop{"CurrentTokenIndex + 1<br/>< DeserializedTokens.Count?"}
    
    MainLoop -->|Yes| NextToken["NextToken<br/>++CurrentTokenIndex"]
    NextToken --> CheckDebug{"DebugInfoToken?"}
    CheckDebug -->|Yes| NextToken
    CheckDebug -->|No| CheckLabel["DecompileLabelForToken()"]
    
    CheckLabel --> Decompile["token.Decompile()"]
    
    Decompile --> ChildDecomp["Child tokens:<br/>DecompileNext()"]
    ChildDecomp --> NestCheck["Check for nest begin/end<br/>at current position"]
    
    NestCheck --> FormatOutput["Format output:<br/>Apply tabs<br/>Add semicolon if _CanAddSemicolon<br/>Add comments"]
    
    FormatOutput --> AppendOutput["Append to output StringBuilder"]
    AppendOutput --> MainLoop
    
    MainLoop -->|No| Complete["Return decompiled string"]
```

### Expression Reconstruction

Tokens form a tree structure through parent-child relationships. During decompilation, each token calls `DecompileNext()` to recursively decompile its children:

**Example**: `a + b * c` bytecode structure
```
FinalFunctionToken (operator+)
├─ LocalVariableToken (a)
├─ FinalFunctionToken (operator*)
│  ├─ LocalVariableToken (b)
│  └─ LocalVariableToken (c)
└─ EndFunctionParmsToken
```

The `operator+` token decompiles by calling `DecompileOperator()`, which:
1. Calls `DecompileNext()` for left operand → returns "a"
2. Calls `DecompileNext()` for right operand → returns "b * c" (recursive)
3. Formats as "a + b * c"

**Operator Precedence**: Function tokens check if child tokens are also operators and wrap them in parentheses when necessary to preserve evaluation order.

**Sources**: [src/ByteCodeDecompiler.cs:459-838](), [src/Core/Tokens/FunctionTokens.cs:42-162]()

---

## Label and Jump Resolution

The decompiler maintains a label table to resolve jump destinations:

```mermaid
graph TB
    subgraph "Label Generation"
        JumpToken["JumpToken.PostDeserialized()"] --> AddLabel["Add ULabelEntry<br/>Name: 'Offset_0xXXX'<br/>Position: CodeOffset"]
        GotoLabel["GotoLabelToken"] --> AddLabel
    end
    
    subgraph "Label Decompilation"
        DecompileToken["Token.Decompile()"] --> CheckLabel["DecompileLabelForToken()"]
        CheckLabel --> FindLabel["Search _TempLabels<br/>for Position == Token.Position"]
        FindLabel -->|Found| FormatLabel["Format as 'labelName:'"]
        FindLabel -->|Not Found| NoLabel["Return empty string"]
        FormatLabel --> DecrementRef["Decrement reference count"]
    end
    
    subgraph "Jump Optimization"
        JumpDecompile["JumpToken.Decompile()"] --> AnalyzeTarget["Analyze CodeOffset target"]
        AnalyzeTarget --> CheckBreak{"Jumps out of<br/>switch/foreach?"}
        CheckBreak -->|Yes| EmitBreak["NoJumpLabel()<br/>return 'break'"]
        CheckBreak -->|No| CheckContinue{"Jumps to<br/>loop start?"}
        CheckContinue -->|Yes| EmitContinue["NoJumpLabel()<br/>return 'continue'"]
        CheckContinue -->|No| EmitGoto["return 'goto label'"]
        
        EmitBreak --> SuppressLabel["Suppress label output"]
        EmitContinue --> SuppressLabel
    end
```

**Label Reference Tracking**: The `_TempLabels` list stores each label with a reference count. When a label is successfully matched during decompilation, its reference count is decremented. Labels with remaining references after decompilation are unreachable and may indicate bytecode obfuscation or errors.

**Sources**: [src/ByteCodeDecompiler.cs:396-414](), [src/Core/Tokens/JumpTokens.cs:104-294](), [src/Core/Classes/UState.cs:8-12]()

---

## Game-Specific Token Customizations

The token system supports game-specific extensions through the `EngineBranch` and `TokenFactory` infrastructure:

### Custom Token Types

Some games introduce entirely new token types:

| Game | Custom Tokens | OpCode Range | Description |
|------|---------------|--------------|-------------|
| Borderlands 2 | `ByteToIntToken`, `ByteToInt64Token` | Custom | Additional cast operations |
| Batman: Arkham Knight | Custom property tokens | Extended | Reduced name serialization format |
| Mass Effect | `StringRefCastToken` | 0x5B-0x5D | String reference conversions |
| Sudden Attack 2 | `Int64Token` variants | 0x61-0x63 | 64-bit integer support |

### Token Factory Overrides

Games can override the token factory to remap opcodes:

**EngineBranchWillow** (Borderlands): Modifies the native table and adds custom property types but uses standard token mappings.

**EngineBranchRSS** (Batman): Remaps flag positions but maintains standard token types.

**EngineBranchSFX** (Mass Effect): Extends cast token table with StringRef types.

### Name Serialization Optimization

Batman: Arkham Knight optimized token serialization by removing the numeric component from name references in bytecode. The `Token.ReadName()` method detects this and uses `ReadNameNoNumber()` instead:

```csharp
protected UName ReadName(IUnrealStream stream)
{
#if BATMAN
    if (stream.Package.Build == UnrealPackage.GameBuild.BuildName.Batman4)
    {
        return ReadNameNoNumber(stream); // Only reads int32 index
    }
#endif
    return stream.ReadNameReference(); // Reads index + number
}
```

**Sources**: [src/Core/Tokens/Token.cs:120-142](), [src/Core/Tokens/CastTokens.cs:109-165](), [src/UnrealPackage.cs:848-877]()

---

## Error Handling and Debugging

### Bad Token Detection

When an invalid opcode is encountered, the decompiler creates a `BadToken`:

```mermaid
flowchart LR
    DeserializeNext["DeserializeNext()"] --> ReadOpcode["ReadByte()"]
    ReadOpcode --> Factory["TokenFactory.CreateToken()"]
    Factory --> Validate{"Valid opcode?"}
    Validate -->|Yes| CreateToken["Instantiate token type"]
    Validate -->|No| CreateBadToken["Create BadToken"]
    CreateBadToken --> LogError["Log assertion failure"]
    LogError --> ReturnBad["Return BadToken<br/>(decompiles to comment)"]
```

### Unresolved Tokens

`UnresolvedToken` indicates a token type that exists but hasn't been implemented for a specific game build. This typically occurs when:
1. A game uses an extended opcode range not yet mapped
2. A token's deserialization format changed in an unsupported way
3. The native function table is incomplete

### Debug Output

Tokens support diagnostic output through:
- `ToString()`: Returns formatted information (type, opcode, offset, size)
- `PreComment`/`PostComment`: Allows tokens to inject comments into decompiled output
- `DEBUG_HIDDENTOKENS`: Conditional compilation flag to show normally-hidden tokens (e.g., `DebugInfoToken`, `NativeParameterToken`)

**Sources**: [src/Core/Tokens/Token.cs:182-211](), [src/ByteCodeDecompiler.cs:138-158]()

---

## Token State Management

The `UByteCodeDecompiler` maintains several state flags during decompilation to control output formatting:

| State Variable | Type | Purpose |
|----------------|------|---------|
| `_IsWithinClassContext` | `bool` | Currently processing a `ClassContextToken` (adds "static." prefix) |
| `_CanAddSemicolon` | `bool` | Current statement should be terminated with semicolon |
| `_MustCommentStatement` | `bool` | Current statement should be commented out |
| `_PostIncrementTabs` | `byte` | Number of indentation levels to add after current line |
| `_PostDecrementTabs` | `byte` | Number of indentation levels to remove after current line |
| `_PreIncrementTabs` | `byte` | Number of indentation levels to add before current line |
| `_PreDecrementTabs` | `byte` | Number of indentation levels to remove before current line |
| `PreComment` | `string` | Comment text to insert before current line |
| `PostComment` | `string` | Comment text to insert after current line |

These flags allow tokens to influence formatting of themselves and subsequent tokens without directly manipulating the output stream.

**Sources**: [src/ByteCodeDecompiler.cs:432-457]()

---

# Page: Nest Manager and Control Flow

# Nest Manager and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/upk/TestUC2/Classes/Labels.uc](Test/upk/TestUC2/Classes/Labels.uc)
- [Test/upk/TestUC2/Make.bat](Test/upk/TestUC2/Make.bat)
- [Test/upk/TestUC2/TestUC2.u](Test/upk/TestUC2/TestUC2.u)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



## Purpose and Scope

The Nest Manager (`NestManager`) is the component of the bytecode decompiler responsible for reconstructing high-level control flow structures (if/else, switch/case, loops) from linear bytecode. During token deserialization, jump tokens register nesting boundaries with the Nest Manager. During decompilation, the Nest Manager inserts opening and closing braces at the correct positions to recreate the original code structure.

For information about the token types that interact with the Nest Manager, see [Bytecode Token System](#4.4). For details on how functions are decompiled, see [Function Decompilation](#4.2).

---

## Nest Manager Architecture

The `NestManager` class maintains a collection of nest markers that define the beginning and end of control flow structures. Each nest is associated with a creator token (the jump/control flow token that generated it) and positioned at specific bytecode offsets.

### Core Classes

```mermaid
classDiagram
    class NestManager {
        +UByteCodeDecompiler Decompiler
        +List~Nest~ Nests
        +AddNest(type, position, endPosition, creator)
        +AddNestBegin(type, position, creator)
        +AddNestEnd(type, position, creator)
        +TryAddNestEnd(type, pos)
    }
    
    class Nest {
        +int Position
        +NestType Type
        +Token Creator
        +IsPastOffset(position)
        +Decompile()
    }
    
    class NestBegin {
        +Decompile() string
    }
    
    class NestEnd {
        +JumpToken HasElseNest
        +Decompile() string
    }
    
    class NestType {
        <<enumeration>>
        Scope
        If
        Else
        ForEach
        Switch
        Case
        Default
        Loop
    }
    
    NestManager o-- Nest
    Nest <|-- NestBegin
    Nest <|-- NestEnd
    Nest --> NestType
    Nest --> Token
```

**Sources:** [src/ByteCodeDecompiler.cs:243-351]()

### Nest Types

The `NestType` enumeration defines all supported control flow structures:

| Nest Type | Description | Used By |
|-----------|-------------|---------|
| `Scope` | Generic scope block | `FilterEditorOnlyToken` |
| `If` | Conditional if statement | `JumpIfNotToken` |
| `Else` | Else branch of if-else | `JumpToken` (linked from if) |
| `ForEach` | Foreach iterator loop | `IteratorToken`, `DynamicArrayIteratorToken` |
| `Switch` | Switch statement | `SwitchToken` |
| `Case` | Individual case in switch | `CaseToken` |
| `Default` | Default case in switch | `CaseToken` (when `IsDefault`) |
| `Loop` | While/do-until loop | `JumpIfNotToken` (when `IsLoop`) |

**Sources:** [src/ByteCodeDecompiler.cs:251-261]()

---

## Control Flow Reconstruction Process

During decompilation, control flow reconstruction occurs in two phases: nest registration during token deserialization, and nest insertion during code generation.

### Phase 1: Nest Registration

**Registration Flow Diagram:**

```mermaid
sequenceDiagram
    participant Token
    participant Decompiler
    participant NestManager
    
    Token->>Token: Deserialize()
    Token->>Token: Analyze jump pattern
    Token->>NestManager: AddNest(type, start, end)
    NestManager->>NestManager: Create NestBegin + NestEnd
    NestManager->>Decompiler: Store in Nests list
    
    Note over Token,NestManager: Different tokens create different nest types
```

**Common Registration Patterns:**

#### If Statement Registration
```mermaid
flowchart TD
    JumpIfNot["JumpIfNotToken<br/>at position P<br/>jumps to offset O"]
    CheckLoop{"Jump loops<br/>back to P?"}
    IsLoop["Register Loop nest<br/>P to O"]
    CheckElse{"Next token at O<br/>is JumpToken?"}
    IsIfElse["Register If nest<br/>Mark jump as HasElseNest"]
    IsIf["Register If nest<br/>P to O"]
    
    JumpIfNot-->CheckLoop
    CheckLoop-->|Yes|IsLoop
    CheckLoop-->|No|CheckElse
    CheckElse-->|Yes|IsIfElse
    CheckElse-->|No|IsIf
```

**Sources:** [src/Core/Tokens/JumpTokens.cs:334-458]()

#### Switch Statement Registration
```mermaid
flowchart TD
    Switch["SwitchToken<br/>at position P"]
    Case1["CaseToken<br/>at position C1<br/>jumps to C1End"]
    Case2["CaseToken<br/>at position C2<br/>jumps to C2End"]
    Default["CaseToken IsDefault<br/>at position D<br/>CodeOffset = 0xFFFF"]
    
    Switch-->|"AddNestBegin(Switch, P)"|NestMgr[NestManager]
    Case1-->|"AddNest(Case, C1, C1End)"|NestMgr
    Case2-->|"AddNest(Case, C2, C2End)"|NestMgr
    Default-->|"AddNestBegin(Default, D)"|NestMgr
    
    Note1["Switch nest closed<br/>when break encountered"]
    Default-->Note1
```

**Sources:** [src/Core/Tokens/JumpTokens.cs:472-574]()

### Phase 2: Nest Insertion

During the main decompilation loop, `DecompileNests()` is called after each token to check if any nest boundaries need to be emitted:

```mermaid
flowchart TD
    Start["After token decompiled"]
    CheckBegin{"Any NestBegin at<br/>current position?"}
    InsertBegin["Output opening brace<br/>Increment indentation<br/>Add to _NestChain"]
    CheckEnd{"Any NestEnd at<br/>current position?"}
    HandleDefault{"Is Default<br/>nest?"}
    AutoBreak["Auto-insert break;<br/>Close Default nest"]
    CheckSwitch{"Is outer nest<br/>Switch?"}
    CloseSwitch["Close Switch nest"]
    InsertEnd["Decrement indentation<br/>Output closing brace<br/>Pop from _NestChain"]
    HandleElse{"Has HasElseNest<br/>marker?"}
    InsertElse["Output 'else'<br/>Open Else nest"]
    Done["Continue"]
    
    Start-->CheckBegin
    CheckBegin-->|Yes|InsertBegin
    InsertBegin-->CheckBegin
    CheckBegin-->|No|CheckEnd
    CheckEnd-->|Yes|HandleDefault
    HandleDefault-->|Yes|AutoBreak
    AutoBreak-->CheckSwitch
    CheckSwitch-->|Yes|CloseSwitch
    CheckSwitch-->|No|InsertEnd
    HandleDefault-->|No|InsertEnd
    CloseSwitch-->InsertEnd
    CheckEnd-->|No|Done
    InsertEnd-->HandleElse
    HandleElse-->|Yes|InsertElse
    InsertElse-->CheckEnd
    HandleElse-->|No|CheckEnd
```

**Sources:** [src/ByteCodeDecompiler.cs:824-914]()

---

## Nest Chain and Stack Management

The `_NestChain` is a stack that tracks currently open nests during decompilation. It enables the decompiler to query the current nesting context.

### Nest Chain Operations

```mermaid
stateDiagram-v2
    [*] --> Empty: InitDecompile()
    
    Empty --> OneNest: NestBegin processed<br/>Push to chain
    OneNest --> TwoNests: NestBegin processed<br/>Push to chain
    TwoNests --> ThreeNests: NestBegin processed<br/>Push to chain
    
    ThreeNests --> TwoNests: NestEnd processed<br/>Pop from chain
    TwoNests --> OneNest: NestEnd processed<br/>Pop from chain
    OneNest --> Empty: NestEnd processed<br/>Pop from chain
    
    note right of ThreeNests
        _NestChain = [Nest1, Nest2, Nest3]
        Nest3 is the innermost/current nest
    end note
```

### Context Query Methods

The decompiler provides two methods for querying nest context:

**IsWithinNest(NestType)** - Checks if execution is within any nest of the given type in the entire stack:

```
_NestChain: [Loop, If, Case]
IsWithinNest(Loop) → Returns Loop nest
IsWithinNest(Switch) → Returns null
```

**IsInNest(NestType)** - Checks if the current (top of stack) nest is of the given type:

```
_NestChain: [Loop, If, Case]
IsInNest(Case) → Returns Case nest
IsInNest(Loop) → Returns null
```

**Usage Example in ReturnToken:**
```
if (IsInNest(NestType.Default) != null)
{
    // Auto-close switch when return in default case
    TryAddNestEnd(NestType.Switch, Position + Size);
}
```

**Sources:** [src/ByteCodeDecompiler.cs:357-375](), [src/Core/Tokens/JumpTokens.cs:30-32, 55-58]()

---

## Label Management

Labels mark specific bytecode positions that are referenced by `goto` statements or implicit loop/jump destinations.

### Label Registration

Labels are registered in two ways:

**Explicit Labels (from LabelTableToken):**
- State labels defined in source code
- Named labels (e.g., "Begin", "NextLabel")
- Stored during deserialization

**Implicit Labels (from JumpToken):**
- Generated for goto targets
- Named using offset format: "J0x" + hex offset (e.g., "J0x42")
- Created by `PostDeserialized()` method

```mermaid
flowchart LR
    LabelTable["LabelTableToken<br/>Deserialize"]
    Jump["JumpToken<br/>PostDeserialized"]
    Labels["_Labels list"]
    TempLabels["_TempLabels<br/>(entry, refCount)"]
    Init["InitDecompile()"]
    Decompile["DecompileLabelForToken()"]
    Output["Label output in code"]
    
    LabelTable-->|"Add named labels"|Labels
    Jump-->|"Add offset labels"|Labels
    Labels-->Init
    Init-->|"Build ref counts"|TempLabels
    TempLabels-->Decompile
    Decompile-->|"Output and remove"|Output
```

**Sources:** [src/ByteCodeDecompiler.cs:674-675, 398-414](), [src/Core/Tokens/JumpTokens.cs:103-114, 677-704]()

### Label Reference Counting

The `_TempLabels` list tracks reference counts to determine if a label is still needed:

```mermaid
flowchart TD
    Init["InitDecompile():<br/>Build _TempLabels<br/>from _Labels"]
    Count["For each label:<br/>Count references<br/>(multiple gotos)"]
    JumpEmit["JumpToken emits goto"]
    CheckRefs{"RefCount > 1?"}
    Decrement["Decrement refCount"]
    Remove["Remove from _TempLabels<br/>(label not output)"]
    Keep["Keep in _TempLabels<br/>(label will be output)"]
    
    Init-->Count
    Count-->JumpEmit
    JumpEmit-->CheckRefs
    CheckRefs-->|Yes|Decrement
    CheckRefs-->|No|Remove
    Decrement-->Keep
```

This prevents outputting labels that are no longer referenced (e.g., when a jump is converted to `break` or `continue`).

**Sources:** [src/ByteCodeDecompiler.cs:398-414, 805-822](), [src/Core/Tokens/JumpTokens.cs:315-331]()

---

## Jump Token Decompilation Logic

Jump tokens implement complex logic to convert bytecode jumps into high-level control flow statements.

### Jump Pattern Analysis

**Decision Tree for JumpToken:**

```mermaid
flowchart TD
    Start["JumpToken<br/>Position P<br/>CodeOffset O"]
    Forward{"O >= P?<br/>(Forward jump)"}
    
    CheckSwitch{"MarkedAsSwitchBreak<br/>OR JumpsOutOfSwitch<br/>AND in Case/Default?"}
    EmitBreak["Output: break;<br/>TryAddNestEnd(Switch)"]
    
    CheckForEach{"In ForEach nest?"}
    CheckIterEnd{"O == iterator.CodeOffset?"}
    EmitFEBreak["Output: break;"]
    CheckIterNext{"TokenAt(O) is<br/>IteratorNextToken?"}
    EmitContinue["Output: continue;"]
    
    CheckLoop{"In Loop nest?"}
    CheckLoopBreak{"O == loop.CodeOffset?"}
    EmitLoopBreak["Output: goto (loop end)"]
    CheckLoopCont{"O+10 == loop.CodeOffset?"}
    EmitLoopCont["Output: goto (loop continue)"]
    
    CheckElse{"Has LinkedIfNest?"}
    CheckElseValid{"Would break parent<br/>scope?"}
    EmitElse["Return empty<br/>(else handled by nest)"]
    
    CheckNextToken{"O == P + Size?"}
    RemoveJump["Return empty<br/>(no-op jump)"]
    
    EmitGoto["Output: goto Jxx;"]
    
    Start-->Forward
    Forward-->|Yes|CheckSwitch
    Forward-->|No|EmitGoto
    
    CheckSwitch-->|Yes|EmitBreak
    CheckSwitch-->|No|CheckForEach
    
    CheckForEach-->|Yes|CheckIterEnd
    CheckForEach-->|No|CheckLoop
    CheckIterEnd-->|Yes|EmitFEBreak
    CheckIterEnd-->|No|CheckIterNext
    CheckIterNext-->|Yes|EmitContinue
    CheckIterNext-->|No|CheckLoop
    
    CheckLoop-->|Yes|CheckLoopBreak
    CheckLoop-->|No|CheckElse
    CheckLoopBreak-->|Yes|EmitLoopBreak
    CheckLoopBreak-->|No|CheckLoopCont
    CheckLoopCont-->|Yes|EmitLoopCont
    CheckLoopCont-->|No|CheckElse
    
    CheckElse-->|Yes|CheckElseValid
    CheckElse-->|No|CheckNextToken
    CheckElseValid-->|No|EmitElse
    CheckElseValid-->|Yes|EmitGoto
    
    CheckNextToken-->|Yes|RemoveJump
    CheckNextToken-->|No|EmitGoto
```

**Sources:** [src/Core/Tokens/JumpTokens.cs:154-281]()

---

## If-Else Pattern Detection

Detecting if-else structures requires analyzing the relationship between consecutive jump tokens.

### If-Else Structure Recognition

```mermaid
sequenceDiagram
    participant Code as Bytecode
    participant JIN as JumpIfNotToken
    participant Jump as JumpToken
    participant NM as NestManager
    
    Note over Code: Pattern:<br/>JumpIfNot to O1<br/>...<br/>Jump to O2<br/>O1: else code
    
    Code->>JIN: At position P<br/>condition jumps to O1
    JIN->>JIN: Deserialize condition
    JIN->>Code: Scan forward to O1
    Code->>Jump: Find Jump at O1-1
    Jump->>JIN: Return jump info<br/>(jumps to O2)
    
    alt Is If-Else Pattern
        JIN->>NM: AddNest(If, P, O1)
        JIN->>Jump: LinkedIfNest = nestEnd
        Note over Jump: Mark as potential else
        JIN->>NM: NestEnd.HasElseNest = Jump
    else Is Simple If
        JIN->>NM: AddNest(If, P, O1)
    end
```

When the jump is later decompiled:
- If `LinkedIfNest` is set and valid, output nothing (else nest handles it)
- Otherwise, output `goto` statement

**Sources:** [src/Core/Tokens/JumpTokens.cs:401-448]()

---

## Switch Statement Handling

Switch statements have complex nesting behavior involving multiple case blocks and an optional default block.

### Switch Nest Lifecycle

```mermaid
stateDiagram-v2
    [*] --> SwitchOpen: SwitchToken<br/>AddNestBegin(Switch)
    
    SwitchOpen --> Case1Open: CaseToken<br/>AddNest(Case, start, end)
    Case1Open --> Case1Close: Break/Jump
    Case1Close --> Case2Open: CaseToken<br/>AddNest(Case, start, end)
    Case2Open --> Case2Close: Break/Jump
    
    Case2Close --> DefaultOpen: CaseToken IsDefault<br/>AddNestBegin(Default)
    DefaultOpen --> DefaultClose: Break/Return<br/>TryAddNestEnd(Switch)
    
    DefaultClose --> SwitchClose: Auto-close switch<br/>when default closes
    SwitchClose --> [*]
    
    note right of DefaultClose
        Default nest auto-closes
        when outer nest closes,
        inserting implicit break
    end note
```

### Default Case Auto-Closure

The default case has special handling because it often lacks an explicit `break`:

**Auto-Close Logic in DecompileNests:**

```
if (topOfStack.Type == NestType.Default 
    && nestEnd.Type != NestType.Default)
{
    // Outer scope closing, auto-close default
    output += "break;";
    RemoveTab();
    _NestChain.RemoveAt(_NestChain.Count - 1);
    
    // Also close switch if this was last case
    if (switchScope is found)
    {
        output += "}";
        RemoveTab();
        _NestChain.RemoveAt(_NestChain.Count - 1);
    }
}
```

**Sources:** [src/ByteCodeDecompiler.cs:850-873]()

---

## Foreach Loop Handling

Foreach loops use iterator tokens and have special continuation behavior.

### Iterator Pattern

```mermaid
flowchart TD
    Iterator["IteratorToken<br/>Position P<br/>CodeOffset End"]
    Body["Loop body tokens"]
    IterNext["IteratorNextToken"]
    IterPop["IteratorPopToken"]
    End["End position"]
    
    Iterator-->|"AddNest(ForEach, P, End)"|NestMgr[NestManager]
    Iterator-->Body
    Body-->|"Normal flow"|IterNext
    Body-->|"Break"|IterPop
    IterNext-->|"continue;"|Body
    IterPop-->|"break;"|End
    
    Note1["IteratorNextToken<br/>emits 'continue'<br/>unless followed by IteratorPop"]
    Note2["IteratorPopToken<br/>emits 'break'<br/>unless preceded by IteratorNext"]
    
    IterNext-->Note1
    IterPop-->Note2
```

**Token Decompilation Logic:**

| Scenario | Output |
|----------|--------|
| `IteratorNextToken` followed by `IteratorPopToken` | Empty (normal loop end) |
| `IteratorNextToken` alone | `continue;` |
| `IteratorPopToken` preceded by `IteratorNextToken` | Empty (already handled) |
| `IteratorPopToken` alone | `break;` |

**Sources:** [src/Core/Tokens/JumpTokens.cs:576-595, 643-672]()

---

## Special Cases and Edge Handling

### Continue Within If-Else in Loop

When a `continue` statement appears within an if-else structure, the jump pattern can be misidentified as an else branch:

```mermaid
flowchart TD
    Loop["while (condition)"]
    If["if (innerCond)"]
    Continue["Jump to loop start<br/>(continue)"]
    Code["else block code"]
    
    Loop-->If
    If-->|"JumpIfNot"|Code
    If-->|"condition true"|Continue
    Continue-->|"Misdetected as else?"|Check
    Code-->Loop
    
    Check{"Would jump break<br/>parent scope?"}
    Check-->|"Yes"|Correct["Emit: goto (continue)"]
    Check-->|"No"|Wrong["Emit: else { }"]
```

The decompiler checks if the jump would break out of a parent scope to distinguish between else branches and continues.

**Sources:** [src/Core/Tokens/JumpTokens.cs:228-240]()

### Empty Case Blocks

Empty case blocks (case statements with no code before the next case) require special handling to avoid nest mismatch errors.

**Test Case Example:**
```
switch (expr)
{
    case value1:  // Empty
    case value2:  // Empty  
    default:      // Code here
}
```

The decompiler tracks that cases can be empty and avoids creating unnecessary nest boundaries.

**Sources:** [Test/upk/TestUC2/Classes/Labels.uc:47-66]()

### Goto Within Nested Structures

When a `goto` jumps out of multiple nested structures, the decompiler must avoid creating incomplete nest closures:

```mermaid
flowchart TD
    If1["if (a)"]
    If2["if (b)"]
    If3["if (c)"]
    Goto["goto Label;"]
    After["Code after nests"]
    Label["Label:"]
    
    If1-->If2
    If2-->If3
    If3-->Goto
    Goto-.->Label
    If1-->After
    After-->Label
    
    Note["Nests remain open<br/>Label placement closes them"]
```

Labels placed outside nested structures implicitly close all intervening nests.

**Sources:** [Test/upk/TestUC2/Classes/Labels.uc:137-169](), [src/ByteCodeDecompiler.cs:805-822]()

---

## Summary

The Nest Manager is the core control flow reconstruction system that:

1. **Registers nest boundaries** during token deserialization based on jump patterns
2. **Maintains a nest stack** (`_NestChain`) to track current nesting context
3. **Inserts braces and indentation** at appropriate positions during decompilation
4. **Handles special cases** like if-else detection, switch auto-closure, and loop continuations
5. **Manages labels** with reference counting to optimize output

The system transforms linear bytecode with explicit jumps into structured, readable UnrealScript code.

**Primary Sources:** [src/ByteCodeDecompiler.cs:243-914](), [src/Core/Tokens/JumpTokens.cs:13-736]()

---

# Page: Game-Specific Support

# Game-Specific Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)

</details>



UELib must handle binary format variations across hundreds of games spanning Unreal Engine 1 through early Unreal Engine 4. While Unreal Engine provides a baseline package format, individual games often introduce custom serialization logic, new bytecode opcodes, modified flag layouts, and proprietary class types. The game-specific support system enables UELib to adapt its deserialization and decompilation behavior to match the exact binary format produced by each game's custom engine branch.

This section describes the architecture that allows a single codebase to support ~100 distinct game builds without requiring separate implementations for each. For information about the core deserialization pipeline that these customizations modify, see [Deserialization System](#3). For details on how decompiled output is generated, see [Decompilation System](#4).

---

## Build Detection and Attribute Matching

Every package file begins with a `PackageFileSummary` containing version numbers that identify the game. UELib matches these version numbers against a database of ~100 registered game builds to determine the appropriate deserialization strategy.

### Version Number Schema

```mermaid
graph LR
    Summary["PackageFileSummary"] --> Version["Version (uint32)<br/>Engine version"]
    Summary --> LicenseeVersion["LicenseeVersion (uint32)<br/>Game-specific version"]
    Summary --> EngineVersion["EngineVersion (int32)<br/>Build changelist"]
    
    Detect["Build Detection"] --> Version
    Detect --> LicenseeVersion
    Detect --> EngineVersion
    
    Detect --> Match["BuildAttribute Matching"]
    Match --> BuildName["BuildName Enum<br/>~100 game identifiers"]
    BuildName --> Branch["EngineBranch Instance<br/>Customization logic"]
```

**Version Number Components:**
- `Version`: The package format version (e.g., 832 for Borderlands 2)
- `LicenseeVersion`: Game-specific revision within that format (e.g., 46 for BL2)
- `EngineVersion`: Optional changelist number, sometimes encoded with licensee version

Sources: [src/UnrealPackage.cs:108-174]()

### BuildAttribute System

Game builds are identified using the `BuildAttribute` class, which defines version ranges for matching:

```mermaid
graph TB
    BuildAttribute["BuildAttribute<br/>Pattern Matcher"] --> MinVersion["MinVersion (int)"]
    BuildAttribute --> MaxVersion["MaxVersion (int)"]
    BuildAttribute --> MinLicensee["MinLicenseeVersion (uint)"]
    BuildAttribute --> MaxLicensee["MaxLicenseeVersion (uint)"]
    BuildAttribute --> Generation["BuildGeneration<br/>UE1/UE2/UE3/etc"]
    BuildAttribute --> Flags["BuildFlags<br/>ConsoleCooked, etc"]
    
    BuildAttribute --> VerifyMethod["Verify()<br/>Range check logic"]
    
    Summary["Package Summary"] --> VerifyMethod
    VerifyMethod -->|Match| BuildName["BuildName.Borderlands2"]
    VerifyMethod -->|No Match| NextAttribute["Try Next Attribute"]
```

**Attribute Types:**

| Pattern Type | Example | Usage |
|-------------|---------|-------|
| Exact Match | `[Build(832, 46)]` | Single version combination |
| Range Match | `[Build(130, 143, 56u, 59u)]` | Version ranges for BioShock series |
| Multi-Attribute | Multiple `[Build(...)]` on one enum | Games with multiple revisions |

**Example BuildName Definitions:**

```csharp
// Borderlands 2: Exact version match
[Build(832, 46)]
[BuildEngineBranch(typeof(EngineBranchWillow))]
Borderlands2,

// BioShock series: Range match for multiple games
[Build(130, 143, 56u, 59u, BuildGeneration.Vengeance)]
BioShock,

// UDK: Multiple exact versions
[Build(664, 0)]
[Build(727, 0)]
[Build(860, 0)]
UDK,
```

Sources: [src/UnrealPackage.cs:110-174](), [src/UnrealPackage.cs:177-916]()

### Detection Algorithm

```mermaid
flowchart TD
    Start([Package Loaded]) --> ReadSummary["Read PackageFileSummary<br/>Extract Version + LicenseeVersion"]
    ReadSummary --> DetectPlatform["Auto-detect BuildPlatform<br/>Check directory name patterns"]
    
    DetectPlatform --> ManualTarget{BuildTarget<br/>manually set?}
    ManualTarget -->|Yes| UseForcedBuild["Use specified BuildName"]
    ManualTarget -->|No| EnumBuilds["Enumerate BuildName enum<br/>~100 entries"]
    
    EnumBuilds --> IterateAttrs["For each BuildAttribute<br/>on current BuildName"]
    IterateAttrs --> VerifyAttr["attribute.Verify(summary)"]
    VerifyAttr -->|Match| FoundBuild["Found matching build"]
    VerifyAttr -->|No Match| NextAttr{More attributes?}
    
    NextAttr -->|Yes| IterateAttrs
    NextAttr -->|No| NextBuild{More BuildNames?}
    NextBuild -->|Yes| EnumBuilds
    NextBuild -->|No| DefaultBuild["Use BuildName.Default"]
    
    UseForcedBuild --> CreateBranch["Instantiate EngineBranch"]
    FoundBuild --> CreateBranch
    DefaultBuild --> CreateBranch
    
    CreateBranch --> ConfigureBranch["Configure deserialization:<br/>- Token maps<br/>- Flag mappings<br/>- Class types"]
    ConfigureBranch --> Ready([Ready for deserialization])
    
    style VerifyAttr fill:#e1f5ff
    style CreateBranch fill:#ffe1e1
```

The detection occurs in `UnrealPackage` constructor and is cached for the lifetime of the package instance. Manual override is possible via `UnrealPackage.BuildTarget` for packages that fail auto-detection.

Sources: [src/UnrealPackage.cs:108-174](), [README.md:37-42]()

---

## EngineBranch Hierarchy

The `EngineBranch` class hierarchy provides game-specific customization points. Each game family (e.g., Borderlands, Batman, Mass Effect) can define a specialized branch that overrides token maps, flag positions, and deserialization behavior.

### Branch Class Hierarchy

```mermaid
graph TB
    EngineBranch["EngineBranch<br/>(abstract base)"] --> DefaultBranch["DefaultEngineBranch<br/>Standard UE behavior"]
    
    DefaultBranch --> WillowBranch["EngineBranchWillow<br/>Borderlands series"]
    DefaultBranch --> RSSBranch["EngineBranchRSS<br/>Batman series"]
    DefaultBranch --> SFXBranch["EngineBranchSFX<br/>Mass Effect series"]
    DefaultBranch --> APBBranch["EngineBranchAPB<br/>APB: Reloaded"]
    DefaultBranch --> OtherBranches["Other specialized branches<br/>~15 total"]
    
    WillowBranch --> CustomTokens["Custom token map:<br/>AttributeVariableToken<br/>LetAttributeToken"]
    WillowBranch --> CustomProps["Custom properties:<br/>UByteAttributeProperty<br/>UFloatAttributeProperty<br/>UIntAttributeProperty"]
    WillowBranch --> FlagMods["Modified flags:<br/>PropertyFlags.AttributeVariable"]
    
    RSSBranch --> BatmanTokens["Batman-specific tokens"]
    RSSBranch --> BatmanFlags["Remapped flag positions"]
    
    SFXBranch --> MassEffectLogic["ME-specific serialization"]
```

**BuildEngineBranchAttribute Linkage:**

Game builds are linked to their branch via attribute:

```csharp
[BuildEngineBranch(typeof(EngineBranchWillow))]
[Build(832, 46)]
Borderlands2,
```

Sources: [src/UnrealPackage.cs:177-916](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()

### Branch Customization Points

```mermaid
graph TB
    subgraph "EngineBranch Abstract Methods"
        BuildTokenMap["BuildTokenMap()<br/>Opcode → Token type mapping"]
        SetupEnumFlags["Setup flag mappings:<br/>- SetupEnumObjectFlags()<br/>- SetupEnumPropertyFlags()<br/>- SetupEnumFunctionFlags()<br/>- SetupEnumClassFlags()"]
        PostDeserialize["PostDeserializePackage()<br/>Register custom class types"]
    end
    
    subgraph "Customization Outputs"
        TokenMap["TokenMap<br/>Dictionary<byte, Type>"]
        FlagMaps["EnumFlagsMap<br/>Dictionary<Type, ulong[]>"]
        ClassTypes["Registered UObject types<br/>Dictionary<string, Type>"]
    end
    
    BuildTokenMap --> TokenMap
    SetupEnumFlags --> FlagMaps
    PostDeserialize --> ClassTypes
    
    TokenMap --> Decompiler["UByteCodeDecompiler<br/>Token instantiation"]
    FlagMaps --> FlagSystem["UnrealFlags<T><br/>Version-agnostic access"]
    ClassTypes --> ObjectFactory["UObject construction<br/>Export instantiation"]
    
    style BuildTokenMap fill:#e1f5ff
    style SetupEnumFlags fill:#e1f5ff
    style PostDeserialize fill:#e1f5ff
```

**Example: Willow Branch Customizations**

The Borderlands series uses a custom attribute system requiring specialized tokens and properties:

| Customization | Purpose |
|---------------|---------|
| `AttributeVariableToken` | Bytecode token for reading attribute variables |
| `LetAttributeToken` | Bytecode token for assigning attribute values |
| `UByteAttributeProperty` | Property type storing byte-based attributes |
| `UFloatAttributeProperty` | Property type storing float-based attributes |
| `UIntAttributeProperty` | Property type storing integer-based attributes |
| `PropertyFlags.AttributeVariable` | Flag bit identifying attribute properties (0x80000000) |

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()

### Branch Lifecycle

```mermaid
sequenceDiagram
    participant Loader as UnrealLoader
    participant Package as UnrealPackage
    participant Branch as EngineBranch
    participant Factory as Token Factory
    
    Loader->>Package: LoadPackage(path)
    Package->>Package: Deserialize summary
    Package->>Package: Auto-detect BuildName
    
    Package->>Branch: Instantiate branch class
    Branch->>Branch: SetupEnumObjectFlags()
    Branch->>Branch: SetupEnumPropertyFlags()
    Branch->>Branch: SetupEnumFunctionFlags()
    Branch->>Branch: SetupEnumClassFlags()
    Branch->>Branch: BuildTokenMap()
    
    Branch-->>Package: EngineBranch instance
    Package->>Package: Store in Package.Branch
    
    Package->>Branch: PostDeserializePackage()
    Branch->>Package: AddClassType("ByteAttributeProperty", typeof(...))
    Branch->>Package: AddClassType("FloatAttributeProperty", typeof(...))
    
    Note over Package: Ready for InitializePackage()
    
    Package->>Factory: GetTokenFactory()
    Factory->>Branch: Use branch's token map
    Factory-->>Package: Token instances
```

The branch is instantiated once during package deserialization and persists for the lifetime of the `UnrealPackage` instance.

Sources: [src/UnrealPackage.cs:108-174](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

---

## UnrealFlags System

Traditional flag checking uses hardcoded bit masks (e.g., `0x00000001` for `ObjectFlags.Transactional`), which breaks when games remap flag positions. The `UnrealFlags<T>` system provides version-agnostic flag access by mapping semantic flag names to their bit positions in each game build.

### Flag Mapping Architecture

```mermaid
graph TB
    subgraph "Flag Definition (Abstract)"
        FlagEnum["Flag Enum<br/>PropertyFlag, ObjectFlag, etc."]
        FlagIndices["Semantic indices:<br/>0=Edit, 1=Const, 2=Input..."]
    end
    
    subgraph "Build-Specific Mapping"
        EnumFlagsMap["EnumFlagsMap<br/>Dictionary<Type, ulong[]>"]
        BitPositions["ulong[] bit positions<br/>Per-build mappings"]
    end
    
    subgraph "Runtime Usage"
        UnrealFlags["UnrealFlags<PropertyFlag><br/>Wrapper instance"]
        RawValue["RawValue: ulong<br/>Serialized bit field"]
        HasFlag["HasFlag(PropertyFlag.Edit)<br/>Semantic check"]
    end
    
    FlagEnum --> EnumFlagsMap
    FlagIndices --> EnumFlagsMap
    EnumFlagsMap --> BitPositions
    
    BitPositions --> UnrealFlags
    RawValue --> UnrealFlags
    UnrealFlags --> HasFlag
    
    HasFlag --> LookupBit["Look up bit position<br/>from EnumFlagsMap"]
    LookupBit --> TestBit["Test bit in RawValue"]
    TestBit --> Result["bool result"]
```

### Standard vs. Remapped Flags

**Standard UE3 PropertyFlags (DefaultEngineBranch):**
```
PropertyFlag.Edit     → bit 0 (0x0000000000000001)
PropertyFlag.Const    → bit 1 (0x0000000000000002)
PropertyFlag.Input    → bit 2 (0x0000000000000004)
PropertyFlag.ExportObject → bit 3 (0x0000000000000008)
...
```

**Batman Arkham Knight PropertyFlags (EngineBranchRSS with LicenseeVersion ≥ 101):**

The Batman games extensively remap flags using a 47-element mask table. Bits are shuffled to different positions:

```
Serialized bit 0 → Standard flag 0x0000000000000001
Serialized bit 1 → Standard flag 0x0000000000000002
Serialized bit 2 → Standard flag 0x0000000000000004
Serialized bit 3 → Standard flag 0x0000000000000080  // Remapped!
Serialized bit 4 → Standard flag 0x0000000000000010
...
```

The full remapping logic is in [src/Core/Classes/Props/UProperty.cs:232-270]().

### Flag Usage Pattern

```mermaid
sequenceDiagram
    participant Code as User Code
    participant UProperty as UProperty Instance
    participant Flags as UnrealFlags<PropertyFlag>
    participant Map as EnumFlagsMap
    
    Code->>UProperty: HasPropertyFlag(PropertyFlag.Edit)
    UProperty->>Flags: HasFlag(flagIndex)
    Flags->>Map: Get bit position for PropertyFlag.Edit
    Map-->>Flags: Return 0x0000000000000001
    Flags->>Flags: Test bit in RawValue
    Flags-->>UProperty: Return true/false
    UProperty-->>Code: Return result
```

**Code Example:**

Before (hardcoded):
```csharp
// Breaks with remapped flags
if ((PropertyFlags & 0x00000001) != 0) { /* Edit flag */ }
```

After (UnrealFlags):
```csharp
// Works across all builds
if (PropertyFlags.HasFlag(PropertyFlag.Edit)) { /* Edit flag */ }
```

The `UnrealFlags<T>` class handles the bit position lookup internally using the branch's `EnumFlagsMap`.

Sources: [src/Core/Classes/Props/UProperty.cs:26-27](), [src/Core/Classes/Props/UProperty.cs:506-509](), [src/Core/Classes/Props/UProperty.cs:232-270]()

### Flag Types

| Flag Type | Applies To | Typical Bit Count | Example Flags |
|-----------|-----------|-------------------|---------------|
| `ObjectFlag` | `UObject` | 32-64 bits | `Transactional`, `Public`, `LoadForClient` |
| `PropertyFlag` | `UProperty` | 32-64 bits | `Edit`, `Const`, `Net`, `RepNotify` |
| `FunctionFlag` | `UFunction` | 32-64 bits | `Final`, `Native`, `Event`, `Operator` |
| `ClassFlag` | `UClass` | 32 bits | `Abstract`, `Compiled`, `Config` |
| `StructFlag` | `UStruct` | 32 bits | `Native`, `Export`, `HasComponents` |
| `StateFlag` | `UState` | 16-32 bits | `Editable`, `Auto`, `Simulated` |

Each flag type has its own `EnumFlagsMap` entry, allowing per-type remapping.

Sources: [src/Core/Classes/UClass.cs:59](), [src/Core/Classes/Props/UProperty.cs:26](), [src/Core/Classes/UFunction.cs:24](), [src/Core/Classes/UStruct.cs:31](), [src/Core/Classes/UState.cs:42]()

---

## Custom Tokens and Properties

Games frequently extend UnrealScript bytecode with custom opcodes for engine features. UELib supports this through custom token classes and property types registered by `EngineBranch` subclasses.

### Custom Token Registration

```mermaid
graph TB
    subgraph "Token Map Construction"
        BuildTokenMap["EngineBranch.BuildTokenMap()"]
        BaseTokenMap["Call base.BuildTokenMap()<br/>Get standard tokens"]
        ModifyMap["Modify token map:<br/>tokenMap[0x59] = typeof(CustomToken)"]
    end
    
    subgraph "Token Instantiation"
        ByteCodeDecompiler["UByteCodeDecompiler"]
        ReadOpcode["Read opcode byte<br/>from script buffer"]
        LookupToken["tokenMap[opcode]<br/>Get Type"]
        CreateToken["Activator.CreateInstance(type)"]
    end
    
    subgraph "Custom Token Types"
        AttributeVarToken["AttributeVariableToken<br/>Read attribute variable"]
        LetAttrToken["LetAttributeToken<br/>Assign attribute value"]
        LocalVarToken["LocalVariableToken<T><br/>Type-specific local access"]
        ConversionToken["ScriptConversionConstToken<br/>Type conversion logic"]
    end
    
    BuildTokenMap --> BaseTokenMap
    BaseTokenMap --> ModifyMap
    ModifyMap --> TokenMap["Final TokenMap<br/>Dictionary<byte, Type>"]
    
    ByteCodeDecompiler --> ReadOpcode
    ReadOpcode --> LookupToken
    LookupToken --> TokenMap
    TokenMap --> CreateToken
    CreateToken --> AttributeVarToken
    CreateToken --> LetAttrToken
    CreateToken --> LocalVarToken
    CreateToken --> ConversionToken
```

### Borderlands Token Examples

**AttributeVariableToken (Opcode 0x59 in BL1, 0x5E in BL2):**

Reads an attribute property variable reference from bytecode:

```
Bytecode Stream:
  [0x5E] [Object Index] [Property Index]
  
Decompiled Output:
  AttributeClass.AttributeProperty
```

**LetAttributeToken (Opcode 0x5A in BL1, 0x5F in BL2):**

Assigns a value to an attribute property:

```
Bytecode Stream:
  [0x5F] [Target Attribute] [Value Expression]
  
Decompiled Output:
  AttributeProperty = <expression>;
```

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90]()

### Custom Property Types

Borderlands also defines custom property classes for its attribute system:

```mermaid
graph TB
    UProperty["UProperty<br/>Base property class"]
    
    UProperty --> ByteProp["UByteAttributeProperty<br/>byte-based attributes"]
    UProperty --> FloatProp["UFloatAttributeProperty<br/>float-based attributes"]
    UProperty --> IntProp["UIntAttributeProperty<br/>int-based attributes"]
    
    ByteProp --> Registration["Registered via<br/>PostDeserializePackage()"]
    FloatProp --> Registration
    IntProp --> Registration
    
    Registration --> Export["ExportTable.ClassName"]
    Export --> Lookup["UnrealPackage.ConstructObject()"]
    Lookup --> Instantiate["new UByteAttributeProperty()"]
```

**Registration Code Pattern:**

```csharp
public override void PostDeserializePackage(UnrealPackage linker, IUnrealStream stream)
{
    base.PostDeserializePackage(linker, stream);
    
    if (linker.Build == BuildName.Borderlands2 || 
        linker.Build == BuildName.Battleborn)
    {
        linker.AddClassType("ByteAttributeProperty", typeof(UByteAttributeProperty));
        linker.AddClassType("FloatAttributeProperty", typeof(UFloatAttributeProperty));
        linker.AddClassType("IntAttributeProperty", typeof(UIntAttributeProperty));
    }
}
```

When deserializing exports, `UnrealPackage` checks registered class types before falling back to `UnknownObject`.

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

### Battleborn ScriptConversionConstToken

Battleborn (a later Borderlands-engine game) introduces additional token types for runtime script conversions:

**Token Structure:**
```
[Opcode 0x5B] [Conversion Type: byte] [Type-specific data]

Conversion Types:
  0: Single null-terminated byte array
  1: Three null-terminated byte arrays
  2: uint64 + null-terminated byte array
  3: Null-terminated byte array + uint64
  4-6: Single null-terminated byte array
```

This token handles dynamic type conversions that weren't expressible in standard UnrealScript, likely for Battleborn's hero ability system.

Sources: [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69]()

---

## Conditional Compilation

UELib uses preprocessor directives to enable/disable game-specific code at compile time:

```mermaid
graph TB
    ProjectFile["Eliot.UELib.csproj"] --> DefineConstants["DefineConstants"]
    
    DefineConstants --> UE1["UE1, UE2, UE3, UE4<br/>Engine generation flags"]
    DefineConstants --> GameFlags["BORDERLANDS2, BATMAN,<br/>MASS_EFFECT, etc.<br/>~30 game-specific flags"]
    DefineConstants --> BranchFlags["VENGEANCE, SPLINTERCELLX,<br/>SHADOWSTRIKE, etc.<br/>Branch family flags"]
    
    SourceCode["Source Code<br/>.cs files"] --> Ifdef["#if BORDERLANDS2<br/>Game-specific logic<br/>#endif"]
    
    DefineConstants --> Ifdef
    
    Ifdef -->|Defined| IncludeCode["Include code block"]
    Ifdef -->|Not Defined| ExcludeCode["Exclude code block"]
```

**Example Conditional Logic:**

```csharp
// In UClass.cs
protected override void Deserialize()
{
    base.Deserialize();
    
#if BORDERLANDS
    // Swapped serialization order in Borderlands
    if (Package.Build == BuildName.Borderlands)
    {
        Children = _Buffer.ReadObject<UField>();
        ScriptText = _Buffer.ReadObject<UTextBuffer>();
        goto skipChildren;
    }
#endif
    
    // Standard order for most games
    ScriptText = _Buffer.ReadObject<UTextBuffer>();
    Children = _Buffer.ReadObject<UField>();
    
skipChildren:
    // ...
}
```

This allows dead code elimination for games not included in the build configuration, reducing binary size and improving runtime performance.

**Active Defines:**
```
DECOMPILE, BINARYMETADATA, UE1, UE2, UE3, UE4, VENGEANCE, SWAT4, 
UNREAL2, INFINITYBLADE, BORDERLANDS2, GOW2, APB, SPECIALFORCE2, 
XIII, SINGULARITY, THIEF_DS, DEUSEX_IW, BORDERLANDS, MIRRORSEDGE, 
BIOSHOCK, HAWKEN, UT, DISHONORED, REMEMBERME, ALPHAPROTOCOL, 
VANGUARD, TERA, MKKE, TRANSFORMERS, XCOM2, DD2, DCUO, AA2, 
SPELLBORN, BATMAN, MOH, ROCKETLEAGUE, DNF, LSGAME, UNDYING, HP, 
DEVASTATION, BATTLEBORN, SPLINTERCELLX, AHIT, GIGANTIC, ENDWAR, 
SG1, MASS_EFFECT, MOV, MIDWAY, SHADOWSTRIKE, R6, HUXLEY, RM, 
LEAD, BULLETSTORM, ADVENT, SWRepublicCommando, GOWUE, SA2, ACM
```

Sources: [src/Eliot.UELib.csproj:3]()

---

## Testing Game-Specific Builds

UELib's test suite validates each game build using real package files:

```mermaid
graph TB
    TestMethod["PackageTests.TestPackages()"] --> EnvVar["Environment Variable:<br/>UEGamesTestDirectory"]
    
    EnvVar --> GamePath["Path.Join(gamesPath, 'Borderlands2')"]
    GamePath --> EnumFiles["Enumerate *.upk, *.u, *.uasset"]
    
    EnumFiles --> Parallel["Process up to 3 packages<br/>in parallel"]
    
    Parallel --> LoadPkg["UnrealLoader.LoadPackage()"]
    LoadPkg --> DetectBuild["Auto-detect build"]
    DetectBuild --> AssertBuild["Assert detected build<br/>== expected build"]
    
    AssertBuild --> InitPkg["InitializePackage()"]
    InitPkg --> LoadObjects["Load all export objects"]
    LoadObjects --> DeserBytecode["Deserialize bytecode"]
    
    DeserBytecode --> CheckExceptions["Collect exceptions<br/>from failed objects"]
    CheckExceptions --> ReportResults["Report test results"]
```

**Test Data Structure:**

```csharp
[TestMethod]
[DataRow(@"Borderlands2\",
    BuildName.Borderlands2,
    BuildPlatform.PC)]
[DataRow(@"Batman Knight\",
    BuildName.Batman4,
    BuildPlatform.Undetermined)]
public async Task TestPackages(
    string packagesPath,
    BuildName packagesBuild,
    BuildPlatform packagesPlatform)
{
    // Test implementation validates:
    // 1. Build detection accuracy
    // 2. Package initialization success
    // 3. Object deserialization completeness
    // 4. Bytecode deserialization correctness
}
```

Tests cover 40+ game builds with multiple package versions each, ensuring comprehensive validation of the game-specific support system.

Sources: [Test/upk/Builds/PackageTests.cs:1-475]()

---

## Summary

The game-specific support system enables UELib to handle binary format variations through three primary mechanisms:

1. **Build Detection**: Version-based pattern matching using `BuildAttribute` identifies the game from package metadata
2. **EngineBranch Customization**: Subclasses override token maps, flag positions, and class registrations for each game family
3. **UnrealFlags Mapping**: Version-agnostic flag access abstracts away bit position differences between builds

This architecture allows a single codebase to support packages from 1998 (Unreal 1) through 2015+ (early UE4), spanning ~100 distinct game builds with minimal code duplication. New game support is added by defining a `BuildAttribute`, optionally creating an `EngineBranch` subclass, and registering any custom tokens or property types.

For implementation details of the deserialization pipeline that uses these customizations, see [Deserialization System](#3). For information on how custom tokens affect decompiled output, see [Bytecode Token System](#4.4).

---

# Page: Build Detection and GameBuild System

# Build Detection and GameBuild System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)

</details>



## Purpose and Scope

The Build Detection and GameBuild System is responsible for identifying which game and engine version produced a given Unreal package file. This identification is critical because different games and engine versions serialize data in incompatible ways, requiring game-specific deserialization logic. The system matches package version metadata against a database of ~100 known game builds to select the appropriate `EngineBranch` for deserialization.

For information about how detected builds configure engine-specific behavior, see [Engine Branches](#5.2). For the flag mapping system that builds configure, see [UnrealFlags System](#5.3).

---

## Overview

Every Unreal package contains version metadata in its header (`PackageFileSummary`), consisting of:
- **Version**: The engine version number (e.g., 832 for UE3 packages)
- **LicenseeVersion**: A game-specific version number chosen by the licensee

The build detection system uses these two values to match against a database of known game builds defined via `BuildAttribute` annotations on the `BuildName` enum. When a match is found, the package is associated with a `BuildName` (e.g., `Borderlands2`, `Batman4`) and optionally a `BuildGeneration` (e.g., `UE3`, `Vengeance`). This information determines all subsequent deserialization behavior.

**Sources:** [src/UnrealPackage.cs:108-174](), [README.md:83-277]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph Input["Package Input"]
        PkgFile["Package File<br/>.upk, .u, .uasset"]
        Header["PackageFileSummary"]
        Version["Version"]
        LicenseeVersion["LicenseeVersion"]
    end
    
    subgraph BuildDB["Build Database"]
        BuildName["BuildName enum<br/>~100 game identifiers"]
        BuildAttr["BuildAttribute<br/>Version range matchers"]
        FieldInfo["FieldInfo reflection"]
    end
    
    subgraph DetectionLogic["Detection Algorithm"]
        LoadPkg["UnrealLoader.LoadPackage"]
        Deserialize["UnrealPackage.Deserialize"]
        AutoDetect["DetectGameBuild"]
        MatchLoop["Iterate BuildName fields"]
        VerifyMatch["BuildAttribute.Verify"]
        SelectBest["Select best match"]
    end
    
    subgraph Output["Detection Result"]
        DetectedBuild["UnrealPackage.Build<br/>GameBuild instance"]
        BuildNameOut["Build.Name"]
        BuildGenOut["Build.Generation"]
        BuildFlags["Build.Flags"]
        EngineBranch["Configured EngineBranch"]
    end
    
    subgraph Override["Manual Override"]
        BuildTarget["UnrealPackage.BuildTarget"]
        ForcedBuild["Skip auto-detection"]
    end
    
    PkgFile --> LoadPkg
    LoadPkg --> Deserialize
    Deserialize --> Header
    Header --> Version
    Header --> LicenseeVersion
    
    Version --> AutoDetect
    LicenseeVersion --> AutoDetect
    
    BuildTarget --> ForcedBuild
    ForcedBuild --> DetectedBuild
    
    AutoDetect --> MatchLoop
    MatchLoop --> BuildName
    BuildName --> FieldInfo
    FieldInfo --> BuildAttr
    BuildAttr --> VerifyMatch
    
    Version --> VerifyMatch
    LicenseeVersion --> VerifyMatch
    
    VerifyMatch --> SelectBest
    SelectBest --> DetectedBuild
    
    DetectedBuild --> BuildNameOut
    DetectedBuild --> BuildGenOut
    DetectedBuild --> BuildFlags
    
    DetectedBuild --> EngineBranch
```

**Sources:** [src/UnrealPackage.cs:1-36](), [src/UnrealPackage.cs:108-919]()

---

## GameBuild and BuildAttribute

The `GameBuild` class is a nested class within `UnrealPackage` that encapsulates all build-related metadata. The `BuildAttribute` class is a private nested attribute used to annotate `BuildName` enum fields with version matching criteria.

### BuildAttribute Structure

The `BuildAttribute` supports multiple constructor overloads to define version ranges:

| Constructor | Parameters | Match Behavior |
|------------|------------|----------------|
| Exact Match | `minVersion, minLicensee` | Exact equality check |
| Range Match | `minVersion, maxVersion, minLicensee, maxLicensee` | Inclusive range check |
| With Flags | Any of above + `BuildFlags` | Additional platform flags |
| With Generation | Any of above + `BuildGeneration` | Sets generation metadata |

```mermaid
classDiagram
    class BuildAttribute {
        -int _MinVersion
        -int _MaxVersion
        -uint _MinLicensee
        -uint _MaxLicensee
        +BuildGeneration Generation
        +BuildFlags Flags
        -bool _VerifyEqual
        +Verify(GameBuild, PackageFileSummary) bool
    }
    
    class BuildName {
        <<enumeration>>
        Unreal1
        UT
        Borderlands2
        Batman4
        ...
    }
    
    class GameBuild {
        +BuildName Name
        +BuildGeneration Generation
        +BuildFlags Flags
        +EngineBranch Branch
    }
    
    BuildAttribute --> BuildName : annotates
    BuildName --> GameBuild : instantiates
```

**Sources:** [src/UnrealPackage.cs:110-174]()

---

## BuildName Enumeration

The `BuildName` enum defines ~100 distinct game identifiers. Each enum value is annotated with one or more `BuildAttribute` instances that specify the version range(s) that identify that build.

### Example Build Definitions

| BuildName | Version Range | Licensee Range | Generation | Notes |
|-----------|---------------|----------------|------------|-------|
| `Unreal1` | 61 | 0 | UE1 | Original Unreal |
| `UT` | 68-69 | 0 | UE1 | Unreal Tournament |
| `Borderlands2` | 832 | 46 | GB | Gearbox Engine |
| `Batman4` | 863 | 32995 (227 & ~8000) | RSS | Arkham Knight |
| `SCCT_Offline` | 100 | 120-124 | SCX | Multiple SC3 versions |

### Special Cases

Some builds have multiple `BuildAttribute` annotations to cover different releases or platforms:

```mermaid
graph LR
    ME1["ME1 BuildName"]
    
    ME1 --> V1["391/092<br/>Xenon"]
    ME1 --> V2["491/1008<br/>PC"]
    ME1 --> V3["684/153<br/>PS3 ConsoleCooked"]
    ME1 --> V4["684/171<br/>LE ConsoleCooked"]
    
    style ME1 fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** [src/UnrealPackage.cs:177-919](), [README.md:83-277]()

---

## Build Detection Algorithm

The detection algorithm is executed during `UnrealPackage.Deserialize` after reading the `PackageFileSummary`.

```mermaid
flowchart TD
    Start["UnrealPackage.Deserialize"]
    ReadSummary["Read PackageFileSummary<br/>Extract Version & LicenseeVersion"]
    CheckTarget{"BuildTarget<br/>set?"}
    UseTarget["Use BuildTarget as Build.Name"]
    AutoDetect["DetectGameBuild()"]
    
    GetFields["Get all BuildName enum fields<br/>via reflection"]
    IterateFields["Iterate each field"]
    GetAttrs["Get BuildAttribute[] for field"]
    IterateAttrs["Iterate each attribute"]
    CallVerify["attr.Verify(build, summary)"]
    CheckMatch{"Match?"}
    RecordCandidate["Add to candidates list"]
    NextAttr["Next attribute"]
    NextField["Next field"]
    
    SelectBest["Select best candidate<br/>(prefer exact match)"]
    SetBuild["Set Build.Name<br/>Set Build.Generation<br/>Set Build.Flags"]
    ConfigBranch["Configure EngineBranch"]
    
    Start --> ReadSummary
    ReadSummary --> CheckTarget
    CheckTarget -->|Yes| UseTarget
    CheckTarget -->|No| AutoDetect
    
    AutoDetect --> GetFields
    GetFields --> IterateFields
    IterateFields --> GetAttrs
    GetAttrs --> IterateAttrs
    IterateAttrs --> CallVerify
    CallVerify --> CheckMatch
    CheckMatch -->|Yes| RecordCandidate
    CheckMatch -->|No| NextAttr
    RecordCandidate --> NextAttr
    NextAttr -->|More attrs| IterateAttrs
    NextAttr -->|Done| NextField
    NextField -->|More fields| IterateFields
    NextField -->|Done| SelectBest
    
    UseTarget --> SetBuild
    SelectBest --> SetBuild
    SetBuild --> ConfigBranch
```

### Verification Logic

The `BuildAttribute.Verify` method implements the matching logic:

```
if (_VerifyEqual)
    return summary.Version == _MinVersion && summary.LicenseeVersion == _MinLicensee
else
    return summary.Version >= _MinVersion && summary.Version <= _MaxVersion &&
           summary.LicenseeVersion >= _MinLicensee && summary.LicenseeVersion <= _MaxLicensee
```

**Sources:** [src/UnrealPackage.cs:166-173]()

---

## BuildGeneration Classification

The `BuildGeneration` enum provides a coarse-grained classification of engine branches, used to guard conditional deserialization logic via preprocessor directives and runtime checks.

### BuildGeneration Hierarchy

```mermaid
graph TD
    UE["Unreal Engine Versions"]
    
    UE --> UE1["UE1<br/>Unreal, UT"]
    UE --> UE2["UE2 Branch"]
    UE --> UE3["UE3<br/>Standard UE3"]
    UE --> UE4["UE4<br/>Early UE4"]
    
    UE2 --> UE2_Base["UE2<br/>Base UE2"]
    UE2 --> Flesh["Flesh<br/>Thief:DS, Deus Ex:IW"]
    UE2 --> SCX["SCX<br/>Splinter Cell Offline"]
    UE2 --> ShadowStrike["ShadowStrike<br/>SC: Versus/Online"]
    UE2 --> UE2_5["UE2_5<br/>UT2004 era"]
    UE2 --> AGP["AGP<br/>America's Army"]
    UE2 --> Vengeance["Vengeance<br/>Tribes, Swat4, BioShock"]
    UE2 --> Lead["Lead<br/>SC: Blacklist"]
    
    UE3 --> SFX["SFX<br/>Mass Effect"]
    UE3 --> RSS["RSS<br/>Arkham series"]
    UE3 --> HMS["HMS<br/>Transformers"]
    UE3 --> GB["GB<br/>Borderlands"]
    UE3 --> Midway3["Midway3<br/>Midway games"]
```

The `BuildGeneration` enum is defined at [src/UnrealBuild.cs:9-120]().

**Sources:** [src/UnrealBuild.cs:9-120]()

---

## BuildPlatform and BuildFlags

### BuildPlatform

The `BuildPlatform` enum identifies the target platform for a cooked package:

- **`Undetermined`**: Platform not yet detected
- **`PC`**: Optimized for PC (auto-detected from `CookedPC` directory)
- **`Console`**: Optimized for console (auto-detected from `CookedPCConsole` directory; editor data stripped)

### BuildFlags

The `BuildFlags` enum provides legacy flag-based platform detection:

- **`ConsoleCooked`**: Package cooked for console platforms
- **`XenonCooked`**: Package cooked for Xbox 360 (Xenon)

Some `BuildAttribute` instances specify `BuildFlags` to disambiguate platform-specific builds of the same game (e.g., `GoW2` at version 575/000 with `XenonCooked`).

**Sources:** [src/UnrealBuild.cs:122-159]()

---

## OverridePackageVersionAttribute

Some games incorrectly report their package version due to backported features or version bugs. The `OverridePackageVersionAttribute` allows a `BuildName` to override the reported version for deserialization purposes.

### Example Usage

```csharp
[Build(835, 56)] // Reports version 835
[OverridePackageVersion(490, 10)] // Deserialize as version 490
GoWUE
```

This is used for:
- **Gears of War: Ultimate Edition** (`GoWUE`): Reports 835 but deserializes as 490
- **Transformers 3** (`Transformers3`): Reports 846 but deserializes as 587
- **Bioshock Infinite** (`Bioshock_Infinite`): Partially upgraded to 756+

**Sources:** [src/UnrealBuild.cs:161-177](), [src/UnrealPackage.cs:793-796]()

---

## Manual Build Override

Users can bypass auto-detection by setting the `BuildTarget` property before calling `InitializePackage()`:

```csharp
var package = UnrealLoader.LoadPackage(path, FileAccess.Read);
package.BuildTarget = BuildName.Borderlands2; // Force specific build
package.InitializePackage();
```

This is useful for:
- **Ambiguous packages**: Multiple games share the same version numbers
- **Modified packages**: Custom packages that don't match standard patterns
- **Testing**: Forcing a specific branch for experimentation

**Sources:** [README.md:34-46](), [Test/upk/Builds/PackageTests.cs:285-346]()

---

## Build Detection Testing

The test suite validates build detection across ~40 game directories using the `PackageTests.TestPackages` method. Tests verify:

1. Correct `BuildName` detection for all packages in a directory
2. Correct `BuildPlatform` detection based on directory structure
3. Successful package initialization without exceptions
4. Proper handling of forced builds via `BuildTarget`

### Test Data Row Structure

```csharp
[DataRow(@"Borderlands2\",
    BuildName.Borderlands2,      // Expected detected build
    BuildPlatform.PC,            // Expected platform
    BuildName.Borderlands2,      // Forced build (optional)
    BuildGeneration.GB)]         // Forced generation (optional)
```

**Sources:** [Test/upk/Builds/PackageTests.cs:1-469]()

---

## Integration with EngineBranch

Once a build is detected, the system instantiates the appropriate `EngineBranch` subclass using the `BuildEngineBranchAttribute`:

```mermaid
graph LR
    BuildName["BuildName field"]
    BranchAttr["BuildEngineBranchAttribute"]
    Branch["EngineBranch subclass"]
    
    BuildName -->|annotated with| BranchAttr
    BranchAttr -->|specifies| Branch
    
    Branch --> Default["DefaultEngineBranch"]
    Branch --> Willow["EngineBranchWillow"]
    Branch --> RSS["EngineBranchRSS"]
    Branch --> SFX["EngineBranchSFX"]
```

If no `BuildEngineBranchAttribute` is present, the build uses `DefaultEngineBranch`. The selected branch configures:
- Flag mappings for `ObjectFlags`, `PropertyFlags`, `FunctionFlags`, etc.
- Token map for bytecode deserialization
- Custom class types for game-specific properties

**Sources:** [src/UnrealPackage.cs:248-280](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()

---

## Version Ambiguity and Resolution

Multiple games may share the same version numbers, creating ambiguity. The system resolves this through:

1. **Attribute Ordering**: Earlier enum values are checked first
2. **Exact Match Priority**: Exact matches (`_VerifyEqual=true`) are preferred over ranges
3. **Manual Override**: Users can force a specific build via `BuildTarget`

### Ambiguous Version Example

Version 128/029 is shared by both `UT2004` and several other UE2.5 games. The system relies on package analysis and user knowledge to distinguish them.

**Sources:** [src/UnrealPackage.cs:166-173]()

---

## Complete Detection Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant UnrealLoader
    participant UnrealPackage
    participant UPackageStream
    participant PackageFileSummary
    participant BuildAttribute
    participant EngineBranch
    
    User->>UnrealLoader: LoadPackage(path)
    UnrealLoader->>UPackageStream: Create stream
    UnrealLoader->>UnrealPackage: new UnrealPackage(stream)
    
    opt Manual Override
        User->>UnrealPackage: Set BuildTarget
    end
    
    UnrealLoader->>UnrealPackage: Deserialize(stream)
    UnrealPackage->>PackageFileSummary: Read header
    PackageFileSummary-->>UnrealPackage: Version, LicenseeVersion
    
    alt BuildTarget is set
        UnrealPackage->>UnrealPackage: Use BuildTarget as Build
    else Auto-detect
        UnrealPackage->>UnrealPackage: DetectGameBuild()
        loop For each BuildName field
            UnrealPackage->>BuildAttribute: Get attributes via reflection
            loop For each attribute
                UnrealPackage->>BuildAttribute: Verify(build, summary)
                BuildAttribute-->>UnrealPackage: Match result
            end
        end
        UnrealPackage->>UnrealPackage: Select best match
    end
    
    UnrealPackage->>EngineBranch: Instantiate appropriate branch
    EngineBranch-->>UnrealPackage: Configured branch
    
    UnrealPackage-->>User: Package ready for initialization
```

**Sources:** [src/UnrealPackage.cs:108-919]()

---

## Summary

The Build Detection and GameBuild System provides:

- **Automatic identification** of ~100 game builds via version matching
- **Flexible matching** supporting exact values and ranges
- **Manual override** for ambiguous or custom packages
- **Generation classification** for coarse-grained engine branching
- **Platform detection** based on directory structure and flags
- **Version overrides** for games with incorrect metadata
- **Branch integration** to configure deserialization behavior

This system is the foundation for all game-specific customization in UELib, enabling a single codebase to support packages from UE1 (1998) through early UE4 (2015+) across hundreds of game titles.

---

# Page: Engine Branches

# Engine Branches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)

</details>



Engine branches are specialized customization modules that configure UELib's deserialization and decompilation behavior for different Unreal Engine games and engine versions. Each branch provides game-specific mappings for object flags, property flags, function flags, bytecode tokens, and custom property types, allowing a single codebase to support packages from over 100 different game builds spanning Unreal Engine 1 through early Unreal Engine 4.

For information about how builds are detected and assigned to branches, see [Build Detection and GameBuild System](#5.1). For details on the flag mapping system itself, see [UnrealFlags System](#5.3). For game-specific token and property implementations, see [Custom Tokens and Properties](#5.4).

## Purpose and Scope

Engine branches solve the versioning problem inherent in Unreal Engine packages: different games modify the engine's serialization format, flag bit positions, bytecode opcodes, and property types. Rather than littering the codebase with game-specific conditional logic, branches encapsulate these differences into modular configuration objects that are activated during package initialization.

## Branch Architecture

The branch system follows a class hierarchy where `DefaultEngineBranch` provides standard UE1/UE2/UE3 behavior, and specialized subclasses override specific aspects for games that deviate significantly from the standard.

```mermaid
classDiagram
    class EngineBranch {
        <<abstract>>
        +ulong[] PackageFlags
        +ulong[] ObjectFlags
        +ulong[] PropertyFlags
        +ulong[] FunctionFlags
        +ulong[] StructFlags
        +ulong[] StateFlags
        +ulong[] ClassFlags
        +Dictionary EnumFlagsMap
        +Setup(UnrealPackage) void
        +BuildTokenMap(UnrealPackage) TokenMap
        +PostDeserializePackage(UnrealPackage, IUnrealStream) void
    }
    
    class DefaultEngineBranch {
        +SetupEnumPackageFlags(UnrealPackage) void
        +SetupEnumObjectFlags(UnrealPackage) void
        +SetupEnumPropertyFlags(UnrealPackage) void
        +SetupEnumFunctionFlags(UnrealPackage) void
        +SetupEnumStructFlags(UnrealPackage) void
        +SetupEnumStateFlags(UnrealPackage) void
        +SetupEnumClassFlags(UnrealPackage) void
        +BuildTokenMap(UnrealPackage) TokenMap
    }
    
    class EngineBranchWillow {
        +enum PropertyFlags
        +PostDeserializePackage() void
        +SetupEnumFunctionFlags() void
        +BuildTokenMap() TokenMap
    }
    
    class EngineBranchUE4 {
        +SetupEnumPackageFlags() void
        +SetupEnumObjectFlags() void
        +BuildTokenMap() TokenMap
    }
    
    class OtherBranches {
        <<VengeanceBranch>>
        <<SplinterCellBranch>>
        <<BatmanBranch>>
    }
    
    EngineBranch <|-- DefaultEngineBranch
    DefaultEngineBranch <|-- EngineBranchWillow
    DefaultEngineBranch <|-- EngineBranchUE4
    DefaultEngineBranch <|-- OtherBranches
```

Sources: [src/Branch/DefaultEngineBranch.cs:10-19](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-19]()

## Branch Lifecycle

Engine branches are instantiated and configured during package initialization, immediately after build detection.

```mermaid
sequenceDiagram
    participant Loader as UnrealLoader
    participant Package as UnrealPackage
    participant GameBuild as GameBuild.Detect()
    participant Branch as EngineBranch
    participant TokenFactory as Token Factory
    
    Loader->>Package: Deserialize(stream)
    Package->>GameBuild: Detect build from Version/LicenseeVersion
    GameBuild-->>Package: BuildName + BuildGeneration
    Package->>Branch: Instantiate branch for generation
    Package->>Branch: Setup(linker)
    Branch->>Branch: SetupEnumPackageFlags()
    Branch->>Branch: SetupEnumObjectFlags()
    Branch->>Branch: SetupEnumPropertyFlags()
    Branch->>Branch: SetupEnumFunctionFlags()
    Branch->>Branch: SetupEnumStructFlags()
    Branch->>Branch: SetupEnumStateFlags()
    Branch->>Branch: SetupEnumClassFlags()
    Branch->>TokenFactory: BuildTokenMap()
    TokenFactory-->>Branch: TokenMap
    Branch->>Branch: PostDeserializePackage()
    Branch-->>Package: Configured branch
    Package->>Package: InitializePackage()
```

Sources: [src/Core/Classes/UClassDecompiler.cs:100-130](), [Test/upk/Builds/PackageTests.cs:332-368]()

### Setup Phase

The `Setup()` method is called once per package and populates the flag mapping arrays. Each `SetupEnum*Flags()` method maps normalized flag indices to raw bit positions based on the package version.

**Example from DefaultEngineBranch:**

```mermaid
graph LR
    subgraph "Flag Index Space"
        PF0["PropertyFlag.Editable<br/>(index 0)"]
        PF1["PropertyFlag.Input<br/>(index 1)"]
        PF2["PropertyFlag.OptionalParm<br/>(index 2)"]
    end
    
    subgraph "Raw Bit Space (UE1)"
        B0["0x00000020"]
        B1["0x00008000"]
        B2["0x10000000"]
    end
    
    subgraph "Raw Bit Space (UE3)"
        B3["0x00000020"]
        B4["0x00008000"]
        B5["0x10000000"]
    end
    
    PF0 -->|"PropertyFlags[0]"| B0
    PF1 -->|"PropertyFlags[1]"| B1
    PF2 -->|"PropertyFlags[2]"| B2
    
    PF0 -.->|"Version >= 178"| B3
    PF1 -.->|"Version >= 178"| B4
    PF2 -.->|"Version >= 178"| B5
```

Sources: [src/Branch/DefaultEngineBranch.cs:127-144](), [src/Branch/DefaultEngineBranch.cs:243-363]()

## Customization Categories

### Flag Mappings

Branches populate seven flag mapping arrays, each sized to the corresponding enum's member count. These arrays map normalized flag indices to raw bit values.

| Array | Purpose | Example Customization |
|-------|---------|----------------------|
| `PackageFlags` | Package-level flags (cooked, encrypted, etc.) | UE1 Encrypted flag at 0x20 |
| `ObjectFlags` | Object instance flags (native, transient, etc.) | UE3 64-bit expansion moves flags |
| `PropertyFlags` | Property/parameter modifiers | UE3 adds Component, RepNotify |
| `FunctionFlags` | Function modifiers (native, exec, etc.) | UE2 adds Public/Private/Protected |
| `StructFlags` | Struct modifiers (atomic, immutable, etc.) | UE3 adds HasComponents |
| `StateFlags` | State modifiers (auto, simulated, etc.) | Minimal variation |
| `ClassFlags` | Class modifiers (abstract, config, etc.) | UE3 adds Interface, Deprecated |

**Property Flags Version Evolution:**

```mermaid
timeline
    title Property Flag Evolution
    section UE1 (v61-68)
        Editable, Input, Net, Const, Transient, Config, Localized, Travel : v61
    section UE2 (v69-177)
        + NoExport, EditConst, EditInline, Deprecated, Button, CommentString : v69
        + EditInlineNotify, EditConstArray : v120
    section UE3 (v178+)
        + Component, AlwaysInit, NoClear : v178
        - Button, CommentString : v178
        + RepNotify, Interp, NonTransactional (64-bit) : v220
        + EditorOnly, NotForConsole, DataBinding, SerializeText : v300
```

Sources: [src/Branch/DefaultEngineBranch.cs:243-363](), [src/UnrealFlags.cs:9-262]()

### Token Maps

The `BuildTokenMap()` method returns a mapping from bytecode opcodes (0x00-0xFF) to `Token` class types. When deserializing bytecode, the decompiler instantiates the token type registered at each opcode.

**Token Map Construction in DefaultEngineBranch:**

[src/Branch/DefaultEngineBranch.cs:592-750]() shows the base token map with version-dependent adjustments:

```
Opcode 0x00 → LocalVariableToken
Opcode 0x0E → ValidateObjectToken (v < 62) or EatStringToken (v >= 62)
Opcode 0x11 → BadToken (v < 62) or NewToken (v >= 62)
Opcode 0x15 → LetBoolToken (v < 249) or LetObjToken (v >= 249)
```

Specialized branches override specific opcodes:

**EngineBranchWillow Token Map Overrides:**

| Game | Opcode | Token Type | Replaces |
|------|--------|------------|----------|
| Borderlands | 0x59 | `AttributeVariableToken` | DynamicArraySortToken |
| Borderlands | 0x5A | `LetAttributeToken` | FilterEditorOnlyToken |
| Borderlands2 | 0x4C-0x51 | `LocalVariableToken<T>` (typed variants) | - |
| Borderlands2 | 0x5E | `AttributeVariableToken` | - |
| Borderlands2 | 0x5F | `LetAttributeToken` | - |
| Battleborn | 0x5B | `ScriptConversionConstToken` | - |

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90](), [src/Branch/DefaultEngineBranch.cs:592-750]()

### Custom Class Types

Branches can register custom `UProperty` subclasses using `PostDeserializePackage()`. This is necessary for games that introduce new property types not present in standard Unreal Engine.

**Willow Branch Class Registration:**

```mermaid
graph TD
    PostDeserialize["PostDeserializePackage()"]
    CheckBuild{"Build == Borderlands2<br/>or Battleborn<br/>or ACM?"}
    Register["linker.AddClassType()"]
    
    ByteAttr["UByteAttributeProperty"]
    FloatAttr["UFloatAttributeProperty"]
    IntAttr["UIntAttributeProperty"]
    
    PostDeserialize --> CheckBuild
    CheckBuild -->|Yes| Register
    Register --> ByteAttr
    Register --> FloatAttr
    Register --> IntAttr
```

[src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]() registers three attribute property types that exist only in Borderlands 2, Battleborn, and Aliens: Colonial Marines. These types serialize additional metadata for the game's attribute system (health, shields, damage, etc.).

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

## Branch Implementation Details

### Version-Dependent Flag Setup

Flag setup methods use version checks to determine which flag bits are valid for a given package. The pattern follows:

1. Set flags that exist in all versions
2. Add flags introduced in specific version ranges
3. Shift flags that moved bit positions (e.g., UE3 64-bit expansion)
4. Zero out flags that were deprecated

**Example: ObjectFlags Setup Logic**

[src/Branch/DefaultEngineBranch.cs:175-241]() demonstrates the version-gated flag setup:

```
// UE1 and UE2
ObjectFlags[ObjectFlag.Public] = 0x00000004 (32-bit)
ObjectFlags[ObjectFlag.Protected] = 0x00000800 (32-bit)

// UE3 (version >= 178): 64-bit expansion
ObjectFlags[ObjectFlag.Protected] = 0x00000100 << 32 (moved to high bits)
ObjectFlags[ObjectFlag.Final] = 0x00 (deprecated)

// UE3 (version >= 249): Archetype support
ObjectFlags[ObjectFlag.ClassDefaultObject] = 0x200 << 32
ObjectFlags[ObjectFlag.ArchetypeObject] = 0x400 << 32
```

### Preprocessor-Based Branching

Some game-specific logic uses preprocessor directives rather than runtime branches. This approach is taken for:

- Games with deeply invasive modifications (DNF, AHIT, Vengeance)
- Logic that affects core serialization paths where performance matters
- Features that require additional data structures not present in base classes

**Preprocessor Symbols in Use:**

| Symbol | Games | Purpose |
|--------|-------|---------|
| `#if BORDERLANDS` | Borderlands 1 | Attribute property handling |
| `#if DNF` | Duke Nukem Forever | Custom property flags, class flags |
| `#if VENGEANCE` | BioShock, Swat4, Tribes | Vengeance-specific flags and tokens |
| `#if AHIT` | A Hat in Time | Custom function flags, property flags |
| `#if TRANSFORMERS` | Transformers | XML package format flag |
| `#if GIGANTIC` | Gigantic | JsonImport/JsonTransient flags |
| `#if XCOM2` | XCOM 2 | Config name property field |

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:42-46](), [src/Core/Classes/UClassDecompiler.cs:253-261](), [src/Core/Classes/UFunctionDecompiler.cs:105-123]()

### Willow Branch Specialization

The Willow branch handles games built on Gearbox's heavily modified UE3 engine (Borderlands series, Battleborn, Aliens: Colonial Marines). Its key customizations:

**1. Custom Property Flag:**
```
PropertyFlags.AttributeVariable = 0x80000000UL
```
[src/Branch/UE3/Willow/EngineBranchWillow.cs:11-15]() defines a high-order bit flag that marks properties as "attribute variables" - Gearbox's runtime-modifiable stat system.

**2. Typed Local Variable Tokens:**
Borderlands 2 introduces six specialized local variable token types (0x4C-0x51) for int, float, byte, bool, object, and potentially dynamic types. These optimize bytecode by encoding the type in the opcode rather than requiring additional type metadata.

**3. Attribute Expression Tokens:**
`AttributeVariableToken` (0x5E) and `LetAttributeToken` (0x5F) handle reading and writing attribute properties, which have a different serialization format than standard properties.

**4. Function Flag Adjustments:**
Battleborn zeroes out K2Pure and DLLImport flags [src/Branch/UE3/Willow/EngineBranchWillow.cs:37-47](), as these bits were repurposed for game-specific functionality.

Sources: [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()

## Conditional Logic Strategies

The branch system employs three strategies for handling variations:

```mermaid
graph TD
    Variation["Game-Specific Variation"]
    
    Strategy1["1. Version Check"]
    Strategy2["2. Build Check"]
    Strategy3["3. Preprocessor Directive"]
    
    S1Example["if (linker.Version >= 178)<br/>  use UE3 behavior"]
    S2Example["if (linker.Build == BuildName.Batman2)<br/>  use Batman flag mapping"]
    S3Example["#if DNF<br/>  compile DNF-specific code<br/>#endif"]
    
    Variation --> Strategy1
    Variation --> Strategy2
    Variation --> Strategy3
    
    Strategy1 --> S1Example
    Strategy2 --> S2Example
    Strategy3 --> S3Example
```

**Decision Matrix:**

| Variation Type | Preferred Strategy | Example |
|----------------|-------------------|---------|
| Standard engine evolution across versions | Version check | UE3 64-bit flag expansion [src/Branch/DefaultEngineBranch.cs:208-216]() |
| Game-specific deviation from standard | Build check | Bulletstorm ClassDefaultObject flag [src/Branch/DefaultEngineBranch.cs:234-240]() |
| Deep integration requiring new data fields | Preprocessor directive | DNF property flags [src/Core/Classes/Props/UPropertyDecompiler.cs:515-557]() |
| One-off hotfix for single game | Build check | Battleborn K2Pure flag zeroing [src/Branch/UE3/Willow/EngineBranchWillow.cs:41-47]() |

Sources: [src/Branch/DefaultEngineBranch.cs:146-578](), [src/Core/Classes/Props/UPropertyDecompiler.cs:312-557]()

## Built-in Branches

The following branches are currently implemented:

```mermaid
graph LR
    subgraph "Core Branches"
        Default["DefaultEngineBranch<br/>UE1, UE2, UE3"]
        UE4["EngineBranchUE4<br/>UE4"]
    end
    
    subgraph "Game-Specific Branches"
        Willow["EngineBranchWillow<br/>Borderlands, Battleborn, ACM"]
        Vengeance["EngineBranchVengeance<br/>BioShock, Swat4, Tribes"]
        Splinter["EngineBranchSplinterCell<br/>Rainbow Six, EndWar"]
        Batman["EngineBranchBatman<br/>Arkham series"]
    end
    
    Default -.-> Willow
    Default -.-> Vengeance
    Default -.-> Splinter
    Default -.-> Batman
```

| Branch Class | Games | Key Customizations |
|--------------|-------|-------------------|
| `DefaultEngineBranch` | Standard UE1/UE2/UE3 games | Base flag mappings, standard token map |
| `EngineBranchUE4` | UE4 games | Unversioned properties, new package flags, cook timestamp |
| `EngineBranchWillow` | Borderlands 1/2, Battleborn, ACM | Attribute properties/tokens, typed local vars |
| `EngineBranchVengeance` | BioShock, Swat4, Tribes | Vengeance-specific tokens and flags |
| `EngineBranchSplinterCell` | Splinter Cell series, Rainbow Six | Custom serialization paths |
| `EngineBranchBatman` | Batman Arkham series | Shifted object flags, custom tokens |

Sources: High-level architecture diagrams, [src/Branch/DefaultEngineBranch.cs:10-19](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-19]()

## Creating a Custom Branch

To add support for a new game with non-standard behavior:

```mermaid
flowchart TD
    Start["Identify game deviation"]
    
    Decision1{"Deviation type?"}
    FlagMapping["Flag bit positions changed"]
    NewTokens["New bytecode tokens"]
    NewProperties["New property types"]
    Serialization["Custom serialization logic"]
    
    CreateBranch["Create EngineBranchYourGame : DefaultEngineBranch"]
    
    OverrideSetup["Override SetupEnum*Flags() methods"]
    OverrideTokens["Override BuildTokenMap()"]
    RegisterClasses["Override PostDeserializePackage()"]
    OverrideSerializer["Override SetupSerializer()"]
    
    TestPackages["Add test cases in PackageTests.cs"]
    
    Start --> Decision1
    Decision1 -->|Flags| FlagMapping
    Decision1 -->|Tokens| NewTokens
    Decision1 -->|Properties| NewProperties
    Decision1 -->|Format| Serialization
    
    FlagMapping --> CreateBranch
    NewTokens --> CreateBranch
    NewProperties --> CreateBranch
    Serialization --> CreateBranch
    
    CreateBranch --> OverrideSetup
    CreateBranch --> OverrideTokens
    CreateBranch --> RegisterClasses
    CreateBranch --> OverrideSerializer
    
    OverrideSetup --> TestPackages
    OverrideTokens --> TestPackages
    RegisterClasses --> TestPackages
    OverrideSerializer --> TestPackages
```

**Implementation Steps:**

1. **Identify Package Version:** Determine the package version and licensee version via build detection. See [Build Detection and GameBuild System](#5.1).

2. **Create Branch Subclass:** Inherit from `DefaultEngineBranch` (or `EngineBranchUE4` for UE4 games).

3. **Override Flag Setup:** Override any `SetupEnum*Flags()` methods where bit positions differ. Use version checks to handle multiple build variations of the same game.

4. **Register Custom Tokens:** Override `BuildTokenMap()`, call `base.BuildTokenMap()`, then modify specific opcodes.

5. **Register Custom Properties:** Override `PostDeserializePackage()` and call `linker.AddClassType()` for any custom property types.

6. **Test:** Add test cases in [Test/upk/Builds/PackageTests.cs]() using the `TestPackages` method with your game's package directory.

Sources: [src/Branch/DefaultEngineBranch.cs:123-578](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:17-92](), [Test/upk/Builds/PackageTests.cs:10-379]()

---

# Page: UnrealFlags System

# UnrealFlags System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)

</details>



The UnrealFlags system provides version-agnostic flag handling for Unreal Engine packages across different engine versions and game-specific builds. It decouples flag semantics from their binary representations, enabling UELib to correctly interpret flag values that have different bit positions across UE1, UE2, UE3, and UE4 packages.

For information about build detection and game-specific customizations, see [5.1](#5.1) and [5.2](#5.2). For custom tokens and properties, see [5.4](#5.4).

## Purpose and Problem Statement

Unreal Engine packages serialize flags as raw integer values (32-bit or 64-bit), but the bit positions of these flags have changed across engine versions. For example, the `CPF_Const` property flag is at bit 0x00000040 in UE1/UE2, but may be at a different position in UE3 or game-specific builds like Borderlands or Batman.

Without version-agnostic handling, code would require version checks scattered throughout:

```
if (package.Version < 300)
    return (flags & 0x00000040) != 0; // Old position
else
    return (flags & 0x00000100) != 0; // New position
```

The UnrealFlags system eliminates this by:
1. Using **semantic flag indices** (enum values) instead of raw bit masks
2. Maintaining **flag maps** that translate indices to actual bits per engine version
3. Configuring maps via **EngineBranch** classes during package initialization

Sources: [src/UnrealFlags.cs:1-216]()

## System Architecture

```mermaid
graph TB
    subgraph "Core Components"
        UnrealFlags["UnrealFlags&lt;TEnum&gt;<br/>(Generic Struct)"]
        FlagsMap["ulong[] FlagsMap<br/>(Index → Bits)"]
        RawValue["ulong _RawValue<br/>(Serialized bits)"]
    end
    
    subgraph "Enum Definitions"
        PackageFlag["PackageFlag enum"]
        ObjectFlag["ObjectFlag enum"]
        PropertyFlag["PropertyFlag enum"]
        StructFlag["StructFlag enum"]
        FunctionFlag["FunctionFlag enum"]
        StateFlag["StateFlag enum"]
        ClassFlag["ClassFlag enum"]
    end
    
    subgraph "EngineBranch System"
        EngineBranch["EngineBranch<br/>(Abstract base)"]
        DefaultBranch["DefaultEngineBranch"]
        WillowBranch["EngineBranchWillow"]
        RSSBranch["EngineBranchRSS"]
        EnumFlagsMap["Dictionary&lt;Type, ulong[]&gt;<br/>EnumFlagsMap"]
    end
    
    subgraph "Usage Sites"
        UClass["UClass.ClassFlags"]
        UProperty["UProperty.PropertyFlags"]
        UStruct["UStruct.StructFlags"]
        UFunction["UFunction.FunctionFlags"]
        UState["UState.StateFlags"]
        UObject["UObject.ObjectFlags"]
    end
    
    UnrealFlags --> FlagsMap
    UnrealFlags --> RawValue
    
    PackageFlag -.defines indices.- UnrealFlags
    ObjectFlag -.defines indices.- UnrealFlags
    PropertyFlag -.defines indices.- UnrealFlags
    StructFlag -.defines indices.- UnrealFlags
    FunctionFlag -.defines indices.- UnrealFlags
    StateFlag -.defines indices.- UnrealFlags
    ClassFlag -.defines indices.- UnrealFlags
    
    EngineBranch --> DefaultBranch
    EngineBranch --> WillowBranch
    EngineBranch --> RSSBranch
    
    DefaultBranch -->|populates| EnumFlagsMap
    WillowBranch -->|overrides| EnumFlagsMap
    RSSBranch -->|overrides| EnumFlagsMap
    
    EnumFlagsMap -->|provides| FlagsMap
    
    UClass -.uses.- UnrealFlags
    UProperty -.uses.- UnrealFlags
    UStruct -.uses.- UnrealFlags
    UFunction -.uses.- UnrealFlags
    UState -.uses.- UnrealFlags
    UObject -.uses.- UnrealFlags
```

Sources: [src/UnrealFlags.cs:9-26](), [src/Branch/DefaultEngineBranch.cs:18-144]()

## Core Components

### UnrealFlags&lt;TEnum&gt; Struct

The `UnrealFlags<TEnum>` struct wraps raw flag values with version-aware semantics.

| Component | Type | Purpose |
|-----------|------|---------|
| `_RawValue` | `ulong` | Raw bits deserialized from package |
| `FlagsMap` | `ulong[]` | Maps enum indices to actual bit positions |
| `TEnum` | Generic constraint | Enum type defining flag indices |

**Key Methods:**

- `HasFlag(TEnum flagIndex)` - Checks if a semantic flag is set
- `GetFlag(TEnum flagIndex)` - Returns the raw bits for a flag index
- `GetFlags(params TEnum[] flagIndices)` - Returns combined bits for multiple indices
- `EnumerateFlags()` - Iterates all set flags

Sources: [src/UnrealFlags.cs:9-42](), [src/UnrealFlags.cs:44-90]()

### Flag Indices vs Raw Bits

Flag indices are **position-independent** enum values that represent semantic meaning:

```csharp
public enum PropertyFlag
{
    Editable,        // Index 0
    Const,           // Index 1
    Input,           // Index 2
    ExportObject,    // Index 3
    // ...
    Max,
}
```

The `FlagsMap` array maps these indices to actual bits:

```
FlagsMap[PropertyFlag.Const] = 0x00000040  // UE2
FlagsMap[PropertyFlag.Const] = 0x00000100  // UE3 (hypothetical)
```

Sources: [src/UnrealFlags.cs:44-66]()

### Flag Resolution Flow

```mermaid
flowchart TD
    Start["Client calls<br/>PropertyFlags.HasFlag(PropertyFlag.Const)"]
    
    GetIndex["Convert enum to int index<br/>index = Unsafe.As&lt;TEnum, int&gt;(ref flagIndex)"]
    
    Lookup["Lookup in FlagsMap<br/>ulong flag = FlagsMap[index]"]
    
    BitwiseAnd["Bitwise AND with raw value<br/>result = (_RawValue & flag) != 0"]
    
    Return["Return bool result"]
    
    Start --> GetIndex
    GetIndex --> Lookup
    Lookup --> BitwiseAnd
    BitwiseAnd --> Return
    
    style Start fill:#f9f9f9
    style Return fill:#f9f9f9
```

Sources: [src/UnrealFlags.cs:92-116]()

## EngineBranch Integration

The `EngineBranch` class hierarchy is responsible for populating flag maps during package initialization.

### Branch Setup Process

```mermaid
sequenceDiagram
    participant Package as UnrealPackage
    participant Loader as UnrealLoader
    participant Branch as EngineBranch
    participant Setup as Setup Methods
    participant Map as EnumFlagsMap
    
    Loader->>Package: InitializePackage()
    Package->>Branch: GetBranch(BuildName)
    Branch->>Package: return EngineBranch instance
    Package->>Branch: Setup(package)
    
    Branch->>Setup: SetupEnumPackageFlags()
    Setup->>Map: PackageFlags[PackageFlag.Cooked] = 0x08
    
    Branch->>Setup: SetupEnumObjectFlags()
    Setup->>Map: ObjectFlags[ObjectFlag.Native] = 0x...
    
    Branch->>Setup: SetupEnumPropertyFlags()
    Setup->>Map: PropertyFlags[PropertyFlag.Const] = 0x...
    
    Branch->>Setup: SetupEnumStructFlags()
    Branch->>Setup: SetupEnumFunctionFlags()
    Branch->>Setup: SetupEnumStateFlags()
    Branch->>Setup: SetupEnumClassFlags()
    
    Branch->>Map: EnumFlagsMap.Add(typeof(PropertyFlag), PropertyFlags)
    Branch->>Map: EnumFlagsMap.Add(typeof(ObjectFlag), ObjectFlags)
    Map-->>Package: Flag maps ready
```

Sources: [src/Branch/DefaultEngineBranch.cs:126-144]()

### DefaultEngineBranch Flag Setup

The `DefaultEngineBranch` provides baseline mappings for standard UE1/UE2/UE3 packages:

**SetupEnumPropertyFlags Example:**

```
PropertyFlags[PropertyFlag.Editable] = PropertyFlagsLO.Editable (0x00000001)
PropertyFlags[PropertyFlag.Const] = PropertyFlagsLO.Const (0x00000040)
PropertyFlags[PropertyFlag.Native] = PropertyFlagsLO.Native (0x00000400)

// UE3+ (Version >= 178)
PropertyFlags[PropertyFlag.RepNotify] = PropertyFlagsHO.RepNotify << 32

// Version-specific adjustments
if (linker.Version > 68)
    PropertyFlags[PropertyFlag.EditConst] = PropertyFlagsLO.EditConst
```

Sources: [src/Branch/DefaultEngineBranch.cs:243-361]()

### Game-Specific Overrides

Game-specific branches override flag positions for customized engines:

**EngineBranchRSS (Batman series):**
- Implements custom flag decoding logic
- See [src/Core/Classes/Props/UProperty.cs:232-269]() for Batman flag remapping

**EngineBranchWillow (Borderlands series):**
- Extends `DefaultEngineBranch`
- Adds custom property types and flags

Sources: [src/UnrealPackage.cs:620-622](), [src/UnrealPackage.cs:646-649]()

## Supported Flag Types

The system supports seven major flag categories:

| Enum Type | Applied To | Purpose |
|-----------|-----------|---------|
| `PackageFlag` | `UnrealPackage` | Package-level metadata (cooked, contains map, etc.) |
| `ObjectFlag` | `UObject` (all exports) | Object lifetime and visibility flags |
| `PropertyFlag` | `UProperty` | Property modifiers (const, config, replicated, etc.) |
| `StructFlag` | `UStruct` | Struct compilation flags |
| `FunctionFlag` | `UFunction` | Function attributes (native, static, event, etc.) |
| `StateFlag` | `UState` | State behavior flags |
| `ClassFlag` | `UClass` | Class metadata (abstract, native, config, etc.) |

### PropertyFlag Details

PropertyFlag is the most complex, supporting 40+ semantic flags across UE1-UE4:

| Flag Index | Typical UE2 Bits | Typical UE3 Bits | Meaning |
|------------|------------------|------------------|---------|
| `Editable` | 0x00000001 | 0x00000001 | Visible in editor |
| `Const` | 0x00000040 | 0x00000040 | Read-only |
| `Input` | 0x00000100 | 0x00000100 | Function input param |
| `Native` | 0x00000400 | 0x00000400 | Native property |
| `Transient` | 0x00002000 | 0x00002000 | Not serialized |
| `RepNotify` | N/A | 0x100000000 (HO) | Replication callback |
| `Interp` | N/A | 0x400000000 (HO) | Matinee interpolation |

Sources: [src/UnrealFlags.cs:551-812](), [src/Branch/DefaultEngineBranch.cs:243-361]()

## Usage Patterns

### Deserialization

When deserializing objects, raw flag values are wrapped with the appropriate flag map:

```
// In UProperty.Deserialize()
var propertyFlags = Package.Version >= 178
    ? _Buffer.ReadUInt64()
    : _Buffer.ReadUInt32();

PropertyFlags = new UnrealFlags<PropertyFlag>(
    propertyFlags, 
    _Buffer.Package.Branch.EnumFlagsMap[typeof(PropertyFlag)]
);
```

Sources: [src/Core/Classes/Props/UProperty.cs:229-272]()

### Flag Checking

Code uses semantic flag names rather than raw bits:

```csharp
// Version-agnostic checking
if (PropertyFlags.HasFlag(PropertyFlag.Const))
{
    // Handle const property
}

// Old approach (version-dependent)
if ((PropertyFlags & 0x00000040) != 0) // Brittle!
{
    // Handle const property
}
```

Sources: [src/Core/Classes/Props/UProperty.cs:506-509](), [src/Core/Classes/UClass.cs:183-184]()

### Decompilation

Decompilers enumerate flags to generate UnrealScript:

```csharp
// In UProperty.FormatFlags()
if (HasPropertyFlag(PropertyFlag.Const))
{
    output += "const ";
    copyFlags &= ~PropertyFlags.GetFlag(PropertyFlag.Const);
}
```

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:337-348]()

## Version-Specific Handling

### ObjectFlags Evolution

```mermaid
graph LR
    subgraph "UE1/UE2 (32-bit)"
        UE2_Native["Native<br/>0x00000400"]
        UE2_Public["Public<br/>0x00000004"]
        UE2_Protected["Protected<br/>0x00000800"]
    end
    
    subgraph "UE3 (64-bit)"
        UE3_Native["Native<br/>0x00000400<br/>(unchanged)"]
        UE3_Public["Public<br/>0x00000004<br/>(unchanged)"]
        UE3_Protected["Protected<br/>0x100000000<br/>(moved to HO)"]
        UE3_ClassDefaultObject["ClassDefaultObject<br/>0x200000000<br/>(new HO flag)"]
    end
    
    UE2_Native --> UE3_Native
    UE2_Public --> UE3_Public
    UE2_Protected -.displaced.-> UE3_Protected
```

**Version Cutoff:**
- If `package.Version >= 178` (ObjectFlagsSizeExpandedTo64Bits)
  - Protected flag moved from LO bits to HO bits
  - New flags added in upper 32 bits (ClassDefaultObject, ArchetypeObject)

Sources: [src/Branch/DefaultEngineBranch.cs:208-231]()

### PropertyFlags: 32-bit to 64-bit Transition

| Version Range | Flag Storage | Notable Changes |
|---------------|--------------|-----------------|
| < 68 | 32-bit | Basic UE1 flags only |
| 68-177 | 32-bit | UE2 additions (EditConst, NoExport) |
| ≥ 178 | 64-bit | HO flags added (RepNotify, Interp) |
| ≥ 490 | 64-bit | UE3 maturity (EditorOnly, NotForConsole) |

**Code Pattern:**

```
if (linker.Version >= PackageObjectLegacyVersion.PropertyFlagsSizeExpandedTo64Bits)
{
    PropertyFlags[PropertyFlag.RepNotify] = PropertyFlagsHO.RepNotify << 32;
    PropertyFlags[PropertyFlag.Interp] = PropertyFlagsHO.Interp << 32;
}
```

Sources: [src/Branch/DefaultEngineBranch.cs:323-328]()

### Game-Specific Remapping: Batman Example

Batman: Arkham Knight (RSS branch) uses a custom flag encoding requiring remapping:

```
// Batman v101+ has scrambled flag positions
if (Package.Build == BuildGeneration.RSS && LicenseeVersion >= 101)
{
    ulong[] flagMasks = [...];  // 47-element lookup table
    
    ulong originalFlags = 0;
    ulong bitMask = 1;
    
    foreach (ulong flag in flagMasks)
    {
        if ((propertyFlags & bitMask) != 0)
            originalFlags |= flag;
        bitMask <<= 1;
    }
    
    propertyFlags = originalFlags;
}
```

This remapping happens **before** wrapping in `UnrealFlags<PropertyFlag>`, ensuring the rest of UELib sees normalized flags.

Sources: [src/Core/Classes/Props/UProperty.cs:232-269]()

## Implementation Details

### UnrealFlags&lt;TEnum&gt; Struct Members

```mermaid
classDiagram
    class UnrealFlags~TEnum~ {
        -ulong _RawValue
        +ulong[] FlagsMap
        +UnrealFlags(ulong rawValue, ulong[] flagsMap)
        +UnrealFlags(ulong[] flagsMap, params TEnum[] flagIndices)
        +ulong GetFlag(TEnum flagIndex)
        +ulong GetFlags(params TEnum[] flagIndices)
        +bool HasFlag(TEnum flagIndex)
        +bool HasFlags(ulong rawFlags)
        +IEnumerable~int~ EnumerateFlags()
        +ToString() string
        +implicit operator ulong()
    }
```

**Key Design Decisions:**

1. **Value Type:** Struct avoids heap allocations
2. **Generic Constraint:** `where TEnum : Enum` ensures type safety
3. **Immutable:** Once created, flag values don't change
4. **Implicit Conversion:** Can implicitly cast to `ulong` for raw bit access

Sources: [src/UnrealFlags.cs:9-215]()

### EnumFlagsMap Storage

The `EngineBranch` stores flag maps in a dictionary:

```csharp
public Dictionary<Type, ulong[]> EnumFlagsMap = new();

// Populated in Setup()
EnumFlagsMap.Add(typeof(PropertyFlag), PropertyFlags);
EnumFlagsMap.Add(typeof(ObjectFlag), ObjectFlags);
// ...
```

Each `ulong[]` array has length `(int)FlagEnum.Max`, where the enum's last value is always `Max`.

Sources: [src/Branch/DefaultEngineBranch.cs:137-143]()

## Migration from Legacy Code

UELib contains deprecated methods for backward compatibility:

| Deprecated Method | Modern Equivalent |
|-------------------|-------------------|
| `HasPropertyFlag(uint flag)` | `PropertyFlags.HasFlag(PropertyFlag.X)` |
| `HasClassFlag(ClassFlags flag)` | `ClassFlags.HasFlag(ClassFlag.X)` |
| `HasFunctionFlag(FunctionFlags flag)` | `FunctionFlags.HasFlag(FunctionFlag.X)` |

**Example Migration:**

```csharp
// Old (version-dependent):
if ((PropertyFlags & 0x00000040) != 0)

// Intermediate (still brittle):
if (HasPropertyFlag(PropertyFlagsLO.Const))

// Modern (version-agnostic):
if (PropertyFlags.HasFlag(PropertyFlag.Const))
```

Sources: [src/Core/Classes/Props/UProperty.cs:488-504](), [src/Core/Classes/UClass.cs:184]()

---

# Page: Custom Tokens and Properties

# Custom Tokens and Properties

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



This page documents how UELib supports game-specific bytecode tokens and property types through the engine branch system. Custom tokens enable games to extend the Unreal Engine's bytecode instruction set with proprietary operations, while custom properties allow specialized data types beyond the standard UE property system.

For the overall engine branch architecture, see [Engine Branches](#5.2). For version-agnostic flag handling, see [UnrealFlags System](#5.3).

---

## Overview

Games built on Unreal Engine frequently modify the engine's scripting system by adding:

1. **Custom Bytecode Tokens**: New expression opcodes with specialized serialization and decompilation logic
2. **Custom Property Types**: New `UProperty` subclasses that serialize game-specific data formats
3. **Token Map Remapping**: Reassignment of existing opcodes to different token implementations

These customizations are implemented in `EngineBranch` subclasses, which configure the deserialization and decompilation pipeline for specific game builds.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:1-92]()

---

## Token Customization Architecture

```mermaid
graph TB
    subgraph "Package Loading"
        Package["UnrealPackage"]
        BuildDetection["GameBuild Detection"]
        Branch["EngineBranch Instance"]
    end
    
    subgraph "Token Factory Setup"
        BuildTokenMap["BuildTokenMap()"]
        TokenMap["TokenMap<br/>(byte opcode → Type)"]
        DefaultMap["Default Token Mappings<br/>0x00-0x5F"]
        CustomMap["Custom Token Mappings<br/>Game-specific opcodes"]
    end
    
    subgraph "Deserialization"
        ByteCode["Bytecode Stream"]
        ReadOpCode["Read OpCode Byte"]
        GetToken["TokenFactory.GetTokenTypeFromOpCode()"]
        CreateToken["TokenFactory.CreateToken()"]
        TokenInstance["Token Instance"]
    end
    
    subgraph "Custom Tokens"
        AttributeToken["AttributeVariableToken"]
        LetAttributeToken["LetAttributeToken"]
        TypedLocalToken["LocalVariableToken<T>"]
        ConversionToken["ScriptConversionConstToken"]
    end
    
    Package --> BuildDetection
    BuildDetection --> Branch
    Branch --> BuildTokenMap
    BuildTokenMap --> DefaultMap
    BuildTokenMap --> CustomMap
    DefaultMap --> TokenMap
    CustomMap --> TokenMap
    
    ByteCode --> ReadOpCode
    ReadOpCode --> GetToken
    TokenMap --> GetToken
    GetToken --> CreateToken
    CreateToken --> TokenInstance
    
    TokenMap -.maps to.-> AttributeToken
    TokenMap -.maps to.-> LetAttributeToken
    TokenMap -.maps to.-> TypedLocalToken
    TokenMap -.maps to.-> ConversionToken
```

**Token Map Construction Flow**

The token factory uses a dictionary mapping opcodes to token types. Engine branches override `BuildTokenMap()` to inject custom mappings:

1. `DefaultEngineBranch.BuildTokenMap()` creates base mappings for standard UE tokens
2. Game-specific branches call `base.BuildTokenMap()` then modify the returned map
3. `UByteCodeDecompiler` uses the finalized map to instantiate tokens during deserialization

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90](), [src/ByteCodeDecompiler.cs:201-218]()

---

## Property Type Registration

```mermaid
graph LR
    subgraph "Package Initialization"
        PostDeserialize["PostDeserializePackage()"]
        AddClassType["AddClassType(name, type)"]
        ClassTypeRegistry["Package.ClassTypeRegistry"]
    end
    
    subgraph "Custom Property Classes"
        ByteAttr["UByteAttributeProperty"]
        FloatAttr["UFloatAttributeProperty"]
        IntAttr["UIntAttributeProperty"]
    end
    
    subgraph "Object Construction"
        ExportTable["Export Table Entry"]
        ClassName["Class Name String"]
        Lookup["ClassTypeRegistry.Lookup()"]
        Construct["Activator.CreateInstance()"]
        PropertyObj["UProperty Instance"]
    end
    
    PostDeserialize --> AddClassType
    AddClassType --> ClassTypeRegistry
    
    ByteAttr -.registered as.-> ClassTypeRegistry
    FloatAttr -.registered as.-> ClassTypeRegistry
    IntAttr -.registered as.-> ClassTypeRegistry
    
    ExportTable --> ClassName
    ClassName --> Lookup
    ClassTypeRegistry --> Lookup
    Lookup --> Construct
    ByteAttr -.instantiated as.-> PropertyObj
    FloatAttr -.instantiated as.-> PropertyObj
    IntAttr -.instantiated as.-> PropertyObj
```

**Custom Property Type Registration**

Games extend the property system by registering custom `UProperty` subclasses:

| Method | Purpose |
|--------|---------|
| `PostDeserializePackage()` | Called after package header deserialization |
| `AddClassType(string, Type)` | Maps UnrealScript class name to .NET type |
| `ClassTypeRegistry` | Dictionary consulted during object construction |

When UELib encounters an export with a custom class name, it checks the registry and instantiates the appropriate .NET type with specialized serialization logic.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

---

## Case Study: Willow Branch (Borderlands)

### Token Customization

The Willow branch (Borderlands franchise) introduces attribute-related tokens for the game's RPG stat system:

| Opcode | Game | Token Type | Purpose |
|--------|------|------------|---------|
| `0x59` | Borderlands | `AttributeVariableToken` | Reference to attribute property |
| `0x5A` | Borderlands | `LetAttributeToken` | Attribute assignment operation |
| `0x5B` | Borderlands GOTYE | `AttributeVariableToken` | (Shifted opcode) |
| `0x5C` | Borderlands GOTYE | `LetAttributeToken` | (Shifted opcode) |
| `0x5E` | Borderlands 2/Battleborn/ACM | `AttributeVariableToken` | (Final opcode) |
| `0x5F` | Borderlands 2/Battleborn/ACM | `LetAttributeToken` | (Final opcode) |

**Opcode shifts** occur because different game versions insert or remove standard tokens, requiring custom tokens to be remapped to available opcode slots.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90]()

### Typed Local Variable Tokens

Borderlands 2, Battleborn, and Aliens: Colonial Marines optimize local variable access with typed tokens:

```mermaid
graph TB
    subgraph "Standard Tokens"
        LocalVar["LocalVariableToken<br/>0x00"]
        FieldRead["Read UField Object"]
        TypeCheck["Runtime Type Check"]
    end
    
    subgraph "Optimized Typed Tokens"
        LocalInt["LocalVariableToken<int><br/>0x4C"]
        LocalFloat["LocalVariableToken<float><br/>0x4D"]
        LocalByte["LocalVariableToken<byte><br/>0x4E"]
        LocalBool["LocalVariableToken<bool><br/>0x4F"]
        LocalObj["LocalVariableToken<UObject><br/>0x50"]
    end
    
    subgraph "Benefits"
        Smaller["Smaller Bytecode<br/>(No UField reference)"]
        Faster["Faster Execution<br/>(Type known at compile-time)"]
    end
    
    LocalVar --> FieldRead
    FieldRead --> TypeCheck
    
    LocalInt --> Smaller
    LocalFloat --> Smaller
    LocalByte --> Smaller
    LocalBool --> Smaller
    LocalObj --> Smaller
    
    LocalInt --> Faster
    LocalFloat --> Faster
    LocalByte --> Faster
    LocalBool --> Faster
    LocalObj --> Faster
```

These typed tokens eliminate the need to serialize a `UField` reference, reducing bytecode size and enabling compile-time type validation.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:70-76]()

### Custom Property Types

Willow games register attribute property types that extend the standard property system:

```mermaid
classDiagram
    class UProperty {
        +Serialize()
        +Deserialize()
    }
    
    class UByteAttributeProperty {
        +Serialize()
        +Deserialize()
        +BaseValue
        +AttributeModifiers[]
    }
    
    class UFloatAttributeProperty {
        +Serialize()
        +Deserialize()
        +BaseValue
        +AttributeModifiers[]
    }
    
    class UIntAttributeProperty {
        +Serialize()
        +Deserialize()
        +BaseValue
        +AttributeModifiers[]
    }
    
    UProperty <|-- UByteAttributeProperty
    UProperty <|-- UFloatAttributeProperty
    UProperty <|-- UIntAttributeProperty
```

**Attribute Properties** store base values plus arrays of modifiers (buffs/debuffs) that apply RPG-style stat calculations. These types are registered in `PostDeserializePackage()` for Borderlands 2, Battleborn, and Aliens: Colonial Marines.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:27-34]()

---

## Battleborn: Script Conversion Token

Battleborn introduces `ScriptConversionConstToken` (opcode `0x5B`) for specialized constant conversions:

```mermaid
graph TD
    Token["ScriptConversionConstToken"]
    OpCode["Read Conversion OpCode"]
    
    Case0["Case 0: Single Byte Array"]
    Case1["Case 1: Three Byte Arrays"]
    Case2["Case 2: Int64 + Byte Array"]
    Case3["Case 3: Byte Array + Int64"]
    Case4["Case 4-6: Single Byte Array"]
    
    Token --> OpCode
    OpCode --> Case0
    OpCode --> Case1
    OpCode --> Case2
    OpCode --> Case3
    OpCode --> Case4
    
    Case0 --> Deserialize["DeserializeNullTerminatedByteArray()"]
    Case1 --> Deserialize
    Case2 --> Int64["Read Int64"]
    Case3 --> Int64
    Case4 --> Deserialize
    
    Int64 --> Deserialize
    Deserialize --> NextExpr["Deserialize Next Expression"]
```

This token handles multiple conversion types based on an internal opcode:

| Internal OpCode | Serialization Format |
|-----------------|----------------------|
| 0 | Null-terminated byte array |
| 1 | Three null-terminated byte arrays |
| 2 | Int64 + null-terminated byte array |
| 3 | Null-terminated byte array + Int64 |
| 4-6 | Null-terminated byte array |

The exact purpose of these conversions is proprietary to Battleborn's scripting system.

**Sources:** [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69](), [src/Branch/UE3/Willow/EngineBranchWillow.cs:83-87]()

---

## Token Map Override Pattern

Engine branches override token mappings using this pattern:

```csharp
protected override TokenMap BuildTokenMap(UnrealPackage linker)
{
    // 1. Build base token map from parent branch
    var tokenMap = base.BuildTokenMap(linker);
    
    // 2. Apply game-specific remappings
    if (linker.Build == BuildName.Borderlands)
    {
        tokenMap[0x59] = typeof(AttributeVariableToken);
        tokenMap[0x5A] = typeof(LetAttributeToken);
    }
    
    // 3. Return modified map
    return tokenMap;
}
```

**Key Points:**

- Token maps are dictionaries: `Dictionary<byte, Type>`
- Opcodes can be **reassigned** to different token types
- Multiple games may use the same opcode for different purposes
- The `TokenFactory` instantiates tokens using `Activator.CreateInstance()`

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:49-90]()

---

## Token Implementation Requirements

Custom token classes must:

1. **Inherit from `Token`**: All tokens extend `UStruct.UByteCodeDecompiler.Token`
2. **Implement `Deserialize()`**: Read serialized data from `IUnrealStream`
3. **Implement `Decompile()`**: Convert token to UnrealScript source text
4. **Call `AlignSize()`**: Update script position tracker for memory alignment
5. **Handle Child Tokens**: Use `DeserializeNext()` for nested expressions

**Example Token Structure:**

```mermaid
graph TB
    Token["Custom Token"]
    Deserialize["Deserialize(IUnrealStream)"]
    ReadData["Read Token-Specific Data"]
    AlignSize["Decompiler.AlignSize()"]
    DeserializeChild["DeserializeNext()"]
    Decompile["Decompile()"]
    Output["Return UnrealScript String"]
    
    Token --> Deserialize
    Deserialize --> ReadData
    ReadData --> AlignSize
    AlignSize --> DeserializeChild
    
    Token --> Decompile
    Decompile --> DecompileChild["DecompileNext()"]
    DecompileChild --> Output
```

**Sources:** [src/Core/Tokens/Token.cs:1-212](), [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69]()

---

## Property Type Implementation Requirements

Custom property classes must:

1. **Inherit from `UProperty`**: Base class for all property types
2. **Override `Deserialize()`**: Read property-specific serialization data
3. **Implement `Decompile()`**: Format property declarations and default values
4. **Register in `PostDeserializePackage()`**: Call `AddClassType()` during initialization

**Registration Flow:**

```mermaid
sequenceDiagram
    participant Loader as UnrealLoader
    participant Package as UnrealPackage
    participant Branch as EngineBranch
    participant Registry as ClassTypeRegistry
    
    Loader->>Package: Deserialize()
    Package->>Branch: PostDeserializePackage()
    Branch->>Registry: AddClassType("ByteAttributeProperty", typeof(UByteAttributeProperty))
    Branch->>Registry: AddClassType("FloatAttributeProperty", typeof(UFloatAttributeProperty))
    Branch->>Registry: AddClassType("IntAttributeProperty", typeof(UIntAttributeProperty))
    Package->>Package: InitializePackage()
    Package->>Registry: Lookup("ByteAttributeProperty")
    Registry-->>Package: typeof(UByteAttributeProperty)
    Package->>Package: Activator.CreateInstance()
```

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-35]()

---

## Flag Customization

Custom tokens and properties often require custom flag definitions. Willow branch defines:

```csharp
public enum PropertyFlags : ulong
{
    AttributeVariable = 0x80000000UL
}
```

This flag marks properties as attribute variables, enabling the compiler to use specialized tokens (`AttributeVariableToken`, `LetAttributeToken`) for access and assignment.

Flag mappings are configured in `SetupEnumPropertyFlags()` and similar methods in the engine branch.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:11-15]()

---

## Summary Table: Willow Branch Customizations

| Customization Type | Name | Purpose | Games |
|-------------------|------|---------|-------|
| Token | `AttributeVariableToken` | Read attribute property | BL1, BL2, Battleborn, ACM |
| Token | `LetAttributeToken` | Assign attribute property | BL1, BL2, Battleborn, ACM |
| Token | `LocalVariableToken<T>` | Typed local variable access | BL2, Battleborn, ACM |
| Token | `ScriptConversionConstToken` | Specialized conversions | Battleborn |
| Property | `ByteAttributeProperty` | Byte-based attribute | BL2, Battleborn, ACM |
| Property | `FloatAttributeProperty` | Float-based attribute | BL2, Battleborn, ACM |
| Property | `IntAttributeProperty` | Integer-based attribute | BL2, Battleborn, ACM |
| Flag | `AttributeVariable` | Marks attribute properties | All Willow games |

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:1-92](), [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69]()

---

# Page: Asset Types

# Asset Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Classes/UEnumDecompiler.cs](src/Core/Classes/UEnumDecompiler.cs)
- [src/Core/Classes/UMetaData.cs](src/Core/Classes/UMetaData.cs)
- [src/Core/Classes/UTextBufferDecompiler.cs](src/Core/Classes/UTextBufferDecompiler.cs)
- [src/Core/Tables/UImportTableItem.cs](src/Core/Tables/UImportTableItem.cs)
- [src/Core/Tables/UNameTableItem.cs](src/Core/Tables/UNameTableItem.cs)
- [src/Core/Tables/UObjectTableItem.cs](src/Core/Tables/UObjectTableItem.cs)
- [src/Core/Tables/UTableItem.cs](src/Core/Tables/UTableItem.cs)
- [src/Core/Types/UArray.cs](src/Core/Types/UArray.cs)
- [src/Core/Types/UName.cs](src/Core/Types/UName.cs)
- [src/Engine/Classes/UFont.cs](src/Engine/Classes/UFont.cs)
- [src/Engine/Classes/USound.cs](src/Engine/Classes/USound.cs)
- [src/Engine/Classes/UTexture.cs](src/Engine/Classes/UTexture.cs)
- [src/Engine/Classes/UTexture2D.cs](src/Engine/Classes/UTexture2D.cs)
- [src/Engine/Classes/UTexture2DComposite.cs](src/Engine/Classes/UTexture2DComposite.cs)
- [src/Engine/Classes/UTexture3D.cs](src/Engine/Classes/UTexture3D.cs)
- [src/Engine/Classes/UTextureCube.cs](src/Engine/Classes/UTextureCube.cs)
- [src/Engine/Classes/UTextureRenderTarget2D.cs](src/Engine/Classes/UTextureRenderTarget2D.cs)
- [src/Engine/Classes/UTextureRenderTargetCube.cs](src/Engine/Classes/UTextureRenderTargetCube.cs)

</details>



## Purpose and Scope

This document describes how UELib handles non-code Unreal Engine assets such as textures, sounds, and fonts. These asset types inherit from `UObject` but focus on bulk data management and resource serialization rather than executable code. For information about code-based objects like classes and functions, see [Object Model and Hierarchy](#2.2). For details on how binary data is read from packages, see [Stream System](#3.1).

---

## Overview

UELib provides specialized classes for deserializing common Unreal Engine asset types stored in package files. Unlike code objects (`UClass`, `UFunction`, etc.), asset objects primarily manage binary resource data (textures, audio, fonts) rather than executable bytecode. The library supports three major asset categories:

| Asset Category | Primary Classes | Supported Generations | Export Capability |
|----------------|----------------|----------------------|-------------------|
| Textures | `UTexture`, `UTexture2D`, `UTexture3D`, `UTextureCube` | UE1, UE2, UE2.5, UE3 | Limited |
| Audio | `USound`, `UMusic` | UE1, UE2, UE2.5 | Yes (via `IUnrealExportable`) |
| Fonts | `UFont`, `UMultiFont` | UE1, UE2, UE2.5, UE3 | No |

All asset types inherit from `UObject` and utilize the `UBulkData<T>` structure for efficient bulk data storage. Asset classes are registered using the `[UnrealRegisterClass]` attribute and may restrict support to specific engine generations via `[BuildGeneration]` attributes.

**Sources:** [src/Engine/Classes/USound.cs:8-14](), [src/Engine/Classes/UFont.cs:8-10](), [src/Engine/Classes/UTexture.cs:8-10]()

---

## Asset Type Hierarchy

The following diagram illustrates the inheritance relationships between asset classes and their relationship to the core `UObject` type:

```mermaid
graph TB
    UObject["UObject<br/>(Core base class)"]
    
    subgraph "Texture Hierarchy"
        UBitmapMaterial["UBitmapMaterial"]
        UTexture["UTexture<br/>(Base texture)"]
        UTexture2D["UTexture2D<br/>(2D textures)"]
        UTexture3D["UTexture3D<br/>(3D/volume textures)"]
        UTextureCube["UTextureCube<br/>(Cubemap textures)"]
        UTexture2DComposite["UTexture2DComposite<br/>(Composite textures)"]
        UTextureRenderTarget2D["UTextureRenderTarget2D<br/>(Render targets)"]
        UTextureRenderTargetCube["UTextureRenderTargetCube<br/>(Cubemap render targets)"]
    end
    
    subgraph "Audio Hierarchy"
        USound["USound<br/>(Audio assets)"]
        UMusic["UMusic<br/>(Music assets)"]
    end
    
    subgraph "Font Hierarchy"
        UFont["UFont<br/>(Font assets)"]
    end
    
    UObject --> UBitmapMaterial
    UObject --> USound
    UObject --> UFont
    
    UBitmapMaterial --> UTexture
    
    UTexture --> UTexture2D
    UTexture --> UTexture3D
    UTexture --> UTextureCube
    UTexture --> UTexture2DComposite
    UTexture --> UTextureRenderTarget2D
    UTexture --> UTextureRenderTargetCube
    
    USound --> UMusic
```

**Sources:** [src/Engine/Classes/UTexture.cs:10](), [src/Engine/Classes/UTexture2D.cs:12](), [src/Engine/Classes/USound.cs:13-275](), [src/Engine/Classes/UFont.cs:10]()

---

## Texture Assets

### Base Texture Class: UTexture

`UTexture` serves as the base class for all texture types in UELib. It inherits from `UBitmapMaterial` and provides version-dependent serialization logic that differs significantly between UE1/UE2 and UE3 generations.

#### Serialization Differences by Generation

**UE1/UE2/UE2.5 (Version < 600):**
- Uses `UArray<LegacyMipMap>` for mipmap storage [src/Engine/Classes/UTexture.cs:15]()
- Each mipmap contains inline `UBulkData<byte>` and dimension data (`USize`, `VSize`, `UBits`, `VBits`) [src/Engine/Classes/UTexture.cs:118-143]()
- Optional compressed mipmap data if `bHasComp` property is true [src/Engine/Classes/UTexture.cs:46-58]()

**UE3 (Version >= 600):**
- Replaced mipmap storage with `UBulkData<byte> SourceArt` [src/Engine/Classes/UTexture.cs:18]()
- Source art contains uncompressed texture data for editor use
- Actual texture data moved to subclasses like `UTexture2D`

**Game-Specific Variations:**
- **Borderlands 2/Battleborn:** Skip `SourceArt` deserialization for non-`UTexture2D` types [src/Engine/Classes/UTexture.cs:27-34]()
- **Battleborn (LicenseeVersion >= 47):** Use custom `UTextureBaseGBX` serialization path with specialized mipmap arrays [src/Engine/Classes/UTexture.cs:64-116]()

```mermaid
graph LR
    UTexture["UTexture.Deserialize()"]
    
    CheckVersion{"Version >= UE3?"}
    
    subgraph "UE3 Path"
        ReadSourceArt["Read SourceArt<br/>(UBulkData)"]
        CheckGame{"Borderlands/<br/>Battleborn?"}
        SkipSourceArt["Skip SourceArt<br/>(game-specific)"]
    end
    
    subgraph "UE1/UE2 Path"
        CheckCompMips{"bHasComp?"}
        ReadOldMips["Read CompMips<br/>(legacy)"]
        ReadMips["Read Mips array<br/>(LegacyMipMap[])"]
    end
    
    UTexture --> CheckVersion
    CheckVersion -->|Yes| ReadSourceArt
    CheckVersion -->|No| CheckCompMips
    
    ReadSourceArt --> CheckGame
    CheckGame -->|Yes| SkipSourceArt
    CheckGame -->|No| Done["Done"]
    
    CheckCompMips -->|Yes| ReadOldMips
    CheckCompMips -->|No| ReadMips
    ReadOldMips --> ReadMips
    ReadMips --> Done
    SkipSourceArt --> Done
```

**Sources:** [src/Engine/Classes/UTexture.cs:20-62]()

---

### UTexture2D: 2D Textures

`UTexture2D` is the most common texture type, representing standard 2D images used for materials, UI, and sprites. It is only registered for UE3 builds via `[BuildGeneration(BuildGeneration.UE3)]` [src/Engine/Classes/UTexture2D.cs:11]().

#### Key Members

| Member | Type | Purpose | Version Requirement |
|--------|------|---------|---------------------|
| `SizeX`, `SizeY` | `uint` | Texture dimensions in pixels | < DisplacedUTextureProperties |
| `Mips` | `UArray<MipMap2D>` | Array of mipmap levels | All UE3 versions |
| `CachedPVRTCMips` | `UArray<MipMap2D>` | PowerVR compressed mipmaps | >= AddedPVRTCToUTexture2D |
| `CachedATITCMips` | `UArray<MipMap2D>` | ATI compressed mipmaps | >= AddedATITCToUTexture2D |
| `CachedETCMips` | `UArray<MipMap2D>` | Ericsson compressed mipmaps | >= AddedETCToUTexture2D |
| `CachedFlashMipData` | `UBulkData<byte>` | Flash Player optimized data | >= AddedATITCToUTexture2D |
| `TextureFileCacheGuid` | `UGuid` | Reference to external texture cache | >= AddedTextureFileCacheGuidToTexture2D |

#### MipMap2D Structure

Each mipmap level is represented by a `MipMap2D` struct implementing `IUnrealSerializableClass`:

```
struct MipMap2D {
    UBulkData<byte> Data;  // Compressed or uncompressed pixel data
    uint SizeX;             // Width of this mip level
    uint SizeY;             // Height of this mip level
}
```

The `Data` field contains the actual texture pixels, typically in a format like DXT1/DXT5. The data is stored externally and loaded on-demand via bulk data mechanisms.

**Sources:** [src/Engine/Classes/UTexture2D.cs:14-157]()

---

### UTexture3D and UTextureCube

#### UTexture3D: Volume Textures

`UTexture3D` represents volumetric textures with depth dimension, primarily used for special effects like fog volumes or 3D noise textures [src/Engine/Classes/UTexture3D.cs:11]().

**Unique Members:**
- `SizeX`, `SizeY`: Stored directly (no version check in UE3)
- `Mips`: Array of `MipMap3D` structures
- Each `MipMap3D` adds `SizeZ` dimension [src/Engine/Classes/UTexture3D.cs:42-63]()

#### UTextureCube: Cubemap Textures

`UTextureCube` represents six-faced cubemap textures used for skyboxes and environment reflections [src/Engine/Classes/UTextureCube.cs:10]().

**Serialization:**
- Similar to `UTexture2D` but stores `numMips` count instead of array [src/Engine/Classes/UTextureCube.cs:26-38]()
- Actual face data stored in base `UTexture` class
- Game-specific: Battleborn uses `UTextureBaseGBX` path for LicenseeVersion >= 47 [src/Engine/Classes/UTextureCube.cs:17-24]()

**Sources:** [src/Engine/Classes/UTexture3D.cs:1-65](), [src/Engine/Classes/UTextureCube.cs:1-42]()

---

### Specialized Texture Types

#### UTexture2DComposite

`UTexture2DComposite` represents layered composite textures created by combining multiple source textures. It has unique deserialization logic that skips `UTexture2D`'s path and deserializes directly from `UTexture` for version >= 600 [src/Engine/Classes/UTexture2DComposite.cs:16-28]().

This is achieved through a function pointer technique that redirects to the `UTexture.Deserialize()` method:

```csharp
var ptr = typeof(UTexture).GetMethod(nameof(Deserialize)).MethodHandle.GetFunctionPointer();
var deserializeFunc = Marshal.GetDelegateForFunctionPointer<_Deserialize>(ptr);
deserializeFunc();
```

#### UTextureRenderTarget2D and UTextureRenderTargetCube

These classes represent textures used as render targets for dynamic rendering. They store dimension and format information but no actual pixel data, as the data is generated at runtime [src/Engine/Classes/UTextureRenderTarget2D.cs:10-33](), [src/Engine/Classes/UTextureRenderTargetCube.cs:10-34]().

**Sources:** [src/Engine/Classes/UTexture2DComposite.cs:1-30](), [src/Engine/Classes/UTextureRenderTarget2D.cs:1-34](), [src/Engine/Classes/UTextureRenderTargetCube.cs:1-34]()

---

## Sound and Music Assets

### USound: Audio Asset Class

`USound` represents audio resources in UE1/UE2/UE2.5 packages. It is marked with `[BuildGenerationRange(BuildGeneration.UE1, BuildGeneration.UE2_5)]` as sound handling was redesigned in UE3 to use `USoundNodeWave` instead [src/Engine/Classes/USound.cs:12]().

#### Core Members

| Member | Type | Purpose |
|--------|------|---------|
| `FileType` | `UName` | Audio format (e.g., "wav", "ogg") |
| `Likelihood` | `float?` | Selection probability in sound groups |
| `RawData` | `UBulkData<byte>` | Raw audio file data (RIFF/WAV format) |

#### Export Capability

`USound` implements the `IUnrealExportable` interface, enabling extraction of raw audio files:

```csharp
public interface IUnrealExportable {
    IEnumerable<string> ExportableExtensions { get; }
    bool CanExport();
    void SerializeExport(string desiredExportExtension, Stream exportStream);
}
```

The implementation:
1. **ExportableExtensions:** Returns the `FileType` as supported extension [src/Engine/Classes/USound.cs:29]()
2. **CanExport():** Checks if package stream is available and `RawData.StorageSize > 0` [src/Engine/Classes/USound.cs:36-39]()
3. **SerializeExport():** Loads bulk data and writes to export stream [src/Engine/Classes/USound.cs:41-47]()

#### Game-Specific Variations

**Splinter Cell Series:**
Custom sound system with external .bin file references [src/Engine/Classes/USound.cs:52-118]():
- Stores path to external .bin file instead of inline data
- Supports lip-sync data paths for dialogue
- Uses versioned flags for different Splinter Cell titles

**Rainbow Six Series:**
Similar to Splinter Cell with `DareEvent`/`DareGen` file type system [src/Engine/Classes/USound.cs:122-156]()

**Harry Potter:**
Additional metadata: `flags`, `duration`, `numSamples`, `bitsPerSample`, `numChannels`, `sampleRate` [src/Engine/Classes/USound.cs:157-184]()

**Undying:**
Extended metadata with radius and unknown versioned fields [src/Engine/Classes/USound.cs:186-218]()

**Devastation/UT2003/UT2004:**
Includes `Likelihood` float for sound group selection [src/Engine/Classes/USound.cs:220-238]()

```mermaid
graph TB
    Deserialize["USound.Deserialize()"]
    
    CheckGame{"Game-specific<br/>path?"}
    
    subgraph "Standard Path"
        ReadFileType["Read FileType<br/>(UName)"]
        CheckLikelihood{"Has Likelihood?"}
        ReadLikelihood["Read Likelihood<br/>(float)"]
        ReadRawData["Read RawData<br/>(UBulkData)"]
    end
    
    subgraph "Game-Specific Paths"
        SCXPath["Splinter Cell:<br/>Read .bin path,<br/>flags, lip-sync"]
        R6Path["Rainbow Six:<br/>Read DareEvent/<br/>DareGen data"]
        HPPath["Harry Potter:<br/>Read audio metadata"]
        UndyingPath["Undying:<br/>Read extra fields"]
    end
    
    Deserialize --> CheckGame
    CheckGame -->|Standard| ReadFileType
    CheckGame -->|SCX/R6| SCXPath
    CheckGame -->|HP| HPPath
    CheckGame -->|Undying| UndyingPath
    
    ReadFileType --> CheckLikelihood
    CheckLikelihood -->|Yes| ReadLikelihood
    CheckLikelihood -->|No| ReadRawData
    ReadLikelihood --> ReadRawData
    
    SCXPath --> Done
    R6Path --> Done
    HPPath --> ReadFileType
    UndyingPath --> ReadFileType
    ReadRawData --> Done["Done"]
```

**Sources:** [src/Engine/Classes/USound.cs:1-276]()

---

### UMusic: Music Stream Class

`UMusic` is a specialized subclass of `USound` for music files, marked with `[BuildGeneration(BuildGeneration.UE1)]` [src/Engine/Classes/UMusic.cs:274](). It inherits all serialization logic from `USound` but is used to distinguish streaming music from sound effects in UE1 packages.

**Sources:** [src/Engine/Classes/UMusic.cs:270-276]()

---

## Font Assets

### UFont: Font Data Class

`UFont` represents bitmap font assets containing character glyphs stored as texture pages. Font rendering in Unreal Engine uses pre-rendered character images rather than vector fonts [src/Engine/Classes/UFont.cs:10]().

#### Core Members

| Member | Type | Purpose | Version Requirement |
|--------|------|---------|---------------------|
| `Characters` | `UArray<FontCharacter>` | Array of character glyph data | All versions |
| `Textures` | `UArray<UObject>` | Texture pages containing glyphs | All versions |
| `Kerning` | `int` | Horizontal kerning adjustment | >= KerningAddedToUFont |
| `CharRemap` | `UMap<ushort, ushort>` | Character code remapping table | >= CharRemapAddedToUFont |
| `IsRemapped` | `bool` | Whether remapping is active | >= CharRemapAddedToUFont |

#### FontCharacter Structure

Each character glyph is described by a `FontCharacter` struct [src/Engine/Classes/UFont.cs:120-169]():

```
struct FontCharacter {
    int StartU;              // Left UV coordinate in texture
    int StartV;              // Top UV coordinate in texture
    int USize;               // Width in pixels
    int VSize;               // Height in pixels
    byte TextureIndex;       // Index into Textures array (>= FontPagesDisplaced)
    int VerticalOffset;      // Y-offset for baseline alignment (>= VerticalOffsetAddedToUFont)
}
```

#### Version-Specific Serialization

**Pre-FontPagesDisplaced (< version 122):**
Font data organized as `UArray<FontPage>` where each page bundles a texture with its characters [src/Engine/Classes/UFont.cs:28-56]():

```
struct FontPage {
    UTexture Texture;
    UArray<FontCharacter> Characters;
}
```

The deserializer converts this legacy format to the modern flat arrays during load.

**Post-FontPagesDisplaced:**
Direct serialization of `Characters` and `Textures` arrays with `TextureIndex` linking characters to pages [src/Engine/Classes/UFont.cs:58-65]().

**DNF (Duke Nukem Forever):**
Custom font format not yet supported [src/Engine/Classes/UFont.cs:74-79]().

```mermaid
graph TB
    Deserialize["UFont.Deserialize()"]
    
    CheckVersion{"Version check"}
    
    subgraph "Legacy Format (< v122)"
        ReadPages["Read pages array<br/>(FontPage[])"]
        ReadCharsPerPage["Read charactersPerPage"]
        ConvertFormat["Convert to flat<br/>Characters + Textures"]
        CheckEmpty{"Empty font?"}
        ReadName["Read fontName<br/>+ fontHeight"]
    end
    
    subgraph "Modern Format (>= v122)"
        ReadCharacters["Read Characters<br/>(FontCharacter[])"]
        ReadTextures["Read Textures<br/>(UObject[])"]
    end
    
    subgraph "Optional Data"
        CheckKerning{"Has Kerning?"}
        ReadKerning["Read Kerning"]
        CheckRemap{"Has CharRemap?"}
        ReadCharRemap["Read CharRemap"]
        ReadIsRemapped["Read IsRemapped"]
    end
    
    Deserialize --> CheckVersion
    CheckVersion -->|"< v122"| ReadPages
    CheckVersion -->|">= v122 && < CleanupFonts"| ReadCharacters
    CheckVersion -->|">= CleanupFonts"| Done["Done"]
    
    ReadPages --> ReadCharsPerPage
    ReadCharsPerPage --> ConvertFormat
    ConvertFormat --> CheckEmpty
    CheckEmpty -->|Yes| ReadName
    CheckEmpty -->|No| CheckKerning
    ReadName --> CheckKerning
    
    ReadCharacters --> ReadTextures
    ReadTextures --> CheckKerning
    
    CheckKerning -->|Yes| ReadKerning
    CheckKerning -->|No| CheckRemap
    ReadKerning --> CheckRemap
    
    CheckRemap -->|Yes| ReadCharRemap
    CheckRemap -->|No| Done
    ReadCharRemap --> ReadIsRemapped
    ReadIsRemapped --> Done
```

**Sources:** [src/Engine/Classes/UFont.cs:1-171]()

---

## Bulk Data Management

All asset types use the `UBulkData<T>` structure to manage large binary data blobs efficiently. This structure supports:

1. **Deferred Loading:** Asset objects set `ShouldDeserializeOnDemand = true` [src/Engine/Classes/USound.cs:33](), [src/Engine/Classes/UFont.cs:20]()
2. **External Storage:** Bulk data can reference data stored outside the main package file
3. **Compression:** Supports various compression schemes (game-specific)
4. **Stream-based Access:** Data loaded via `LoadData(stream)` method [src/Engine/Classes/USound.cs:44]()

### Bulk Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `ElementData` | `T[]` | In-memory array of elements |
| `StorageSize` | `int` | Byte size of stored data |
| `ElementCount` | `int` | Number of elements |
| `BulkDataFlags` | `uint` | Storage flags |

### Usage Pattern

```csharp
// 1. Deserialize bulk data structure (reads metadata only)
_Buffer.Read(out RawData);

// 2. Later, load actual data on-demand
RawData.LoadData(Package.Stream);

// 3. Access data
byte[] audioBytes = RawData.ElementData;
```

**Sources:** [src/Engine/Classes/USound.cs:25, 44-46](), [src/Engine/Classes/UTexture.cs:120]()

---

## Common Patterns Across Asset Types

### On-Demand Deserialization

All asset classes enable lazy loading via `ShouldDeserializeOnDemand` flag:

```csharp
public USound() {
    ShouldDeserializeOnDemand = true;
}
```

This defers the `Deserialize()` call until explicitly requested via `Load()`, improving package loading performance for asset-heavy packages.

### Table Integration

Asset objects are stored in the export table like any other `UObject`. The table entry provides:
- **ObjectName:** The asset's identifier [src/Core/Tables/UObjectTableItem.cs:28-34]()
- **ClassIndex:** Reference to asset's class (e.g., "Texture2D", "Sound") [src/Core/Tables/UImportTableItem.cs:30-39]()
- **OuterIndex:** Parent object reference [src/Core/Tables/UObjectTableItem.cs:36-44]()

Assets can be located via standard object queries:
```csharp
var sound = package.Exports.Find(exp => exp.ClassName == "Sound");
```

### Name References

Asset properties frequently use `UName` for string references, which stores:
- **Name:** String content from name table [src/Core/Types/UName.cs:21]()
- **Number:** Optional numeric suffix for array elements [src/Core/Types/UName.cs:18-20]()

Examples: `FileType` in `USound` [src/Engine/Classes/USound.cs:17](), texture names in `UFont.FontPage` [src/Engine/Classes/UFont.cs:104]()

**Sources:** [src/Engine/Classes/USound.cs:31-34](), [src/Engine/Classes/UFont.cs:18-21](), [src/Core/Tables/UObjectTableItem.cs:1-157](), [src/Core/Types/UName.cs:1-118]()

---

# Page: Texture Assets

# Texture Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Engine/Classes/USound.cs](src/Engine/Classes/USound.cs)
- [src/Engine/Classes/UTexture.cs](src/Engine/Classes/UTexture.cs)
- [src/Engine/Classes/UTexture2D.cs](src/Engine/Classes/UTexture2D.cs)
- [src/Engine/Classes/UTexture2DComposite.cs](src/Engine/Classes/UTexture2DComposite.cs)
- [src/Engine/Classes/UTexture3D.cs](src/Engine/Classes/UTexture3D.cs)
- [src/Engine/Classes/UTextureCube.cs](src/Engine/Classes/UTextureCube.cs)
- [src/Engine/Classes/UTextureRenderTarget2D.cs](src/Engine/Classes/UTextureRenderTarget2D.cs)
- [src/Engine/Classes/UTextureRenderTargetCube.cs](src/Engine/Classes/UTextureRenderTargetCube.cs)

</details>



## Purpose and Scope

This document describes how UELib deserializes and represents texture assets from Unreal Engine packages. It covers the texture class hierarchy, mipmap storage formats, compression variants, and game-specific serialization behaviors across Unreal Engine 1 through Unreal Engine 3.

For information about other asset types, see [Sound and Music Assets](#6.2) and [Font Assets](#6.3). For the broader object model that texture classes inherit from, see [Object Model and Hierarchy](#2.2).

**Sources:** All texture class files in [src/Engine/Classes]()

---

## Class Hierarchy

The texture system uses a multi-level inheritance structure where `UTexture` serves as the base class for all texture types. Different texture implementations are specialized for specific use cases (2D, 3D, cube maps, render targets).

```mermaid
graph TB
    UBitmapMaterial["UBitmapMaterial<br/>(Base Material)"]
    UTexture["UTexture<br/>Base texture class<br/>src/Engine/Classes/UTexture.cs"]
    UTexture2D["UTexture2D<br/>2D textures (UE3)<br/>src/Engine/Classes/UTexture2D.cs"]
    UTexture3D["UTexture3D<br/>Volumetric textures (UE3)<br/>src/Engine/Classes/UTexture3D.cs"]
    UTextureCube["UTextureCube<br/>Cubemap textures (UE3)<br/>src/Engine/Classes/UTextureCube.cs"]
    UTexture2DComposite["UTexture2DComposite<br/>Composite textures (UE3)<br/>src/Engine/Classes/UTexture2DComposite.cs"]
    UTextureRenderTarget2D["UTextureRenderTarget2D<br/>2D render targets (UE3)<br/>src/Engine/Classes/UTextureRenderTarget2D.cs"]
    UTextureRenderTargetCube["UTextureRenderTargetCube<br/>Cubemap render targets (UE3)<br/>src/Engine/Classes/UTextureRenderTargetCube.cs"]
    
    UBitmapMaterial --> UTexture
    UTexture --> UTexture2D
    UTexture --> UTexture3D
    UTexture --> UTextureCube
    UTexture --> UTexture2DComposite
    UTexture --> UTextureRenderTarget2D
    UTexture --> UTextureRenderTargetCube
```

**Inheritance Chain:**
- `UObject` → `UBitmapMaterial` → `UTexture` → Derived texture classes

**Build Generation Constraints:**
- `UTexture`: Applicable to all engine versions (UE1-UE3)
- `UTexture2D`, `UTexture3D`, `UTextureCube`, `UTexture2DComposite`, render targets: UE3 only

**Sources:** [src/Engine/Classes/UTexture.cs:1-145](), [src/Engine/Classes/UTexture2D.cs:1-159](), [src/Engine/Classes/UTexture3D.cs:1-66](), [src/Engine/Classes/UTextureCube.cs:1-43]()

---

## Mipmap Storage Architecture

Texture data is stored in **mipmaps** (progressively smaller versions of the texture for rendering at different distances). The storage format differs fundamentally between UE1/UE2 and UE3.

```mermaid
graph TB
    subgraph "Engine Version Detection"
        PackageVersion["Package.Version"]
        Decision{"Version >= UE3?"}
    end
    
    subgraph "Legacy Path (UE1/UE2)"
        LegacyFormat["LegacyMipMap Structure"]
        LegacyFields["UBulkData&lt;byte&gt; Data<br/>int USize, VSize<br/>byte UBits, VBits"]
        CompMips["Optional CompMips<br/>(if bHasComp property set)"]
    end
    
    subgraph "UE3 Path"
        SourceArtPath["Source Art Path"]
        SourceArt["UBulkData&lt;byte&gt; SourceArt<br/>(High-resolution source)"]
        TypeSpecific["Type-Specific Deserialization"]
    end
    
    subgraph "UTexture2D Mipmaps (UE3)"
        MipMap2D["MipMap2D Structure"]
        MipFields2D["UBulkData&lt;byte&gt; Data<br/>uint SizeX, SizeY"]
        PlatformMips["Platform-Specific Mips:<br/>CachedPVRTCMips<br/>CachedATITCMips<br/>CachedETCMips"]
        FlashMips["CachedFlashMipData"]
        TextureGuid["TextureFileCacheGuid"]
    end
    
    subgraph "UTexture3D Mipmaps (UE3)"
        MipMap3D["MipMap3D Structure"]
        MipFields3D["UBulkData&lt;byte&gt; Data<br/>uint SizeX, SizeY, SizeZ"]
    end
    
    PackageVersion --> Decision
    Decision -->|"No (< 300)"| LegacyFormat
    Decision -->|"Yes (>= 300)"| SourceArtPath
    
    LegacyFormat --> LegacyFields
    LegacyFields --> CompMips
    
    SourceArtPath --> SourceArt
    SourceArt --> TypeSpecific
    
    TypeSpecific --> MipMap2D
    TypeSpecific --> MipMap3D
    
    MipMap2D --> MipFields2D
    MipFields2D --> PlatformMips
    PlatformMips --> FlashMips
    FlashMips --> TextureGuid
    
    MipMap3D --> MipFields3D
```

**Version Boundaries:**
- **Legacy Format:** `Version < PackageObjectLegacyVersion.UE3` (300)
- **UE3 Format:** `Version >= PackageObjectLegacyVersion.UE3` (300)

**Sources:** [src/Engine/Classes/UTexture.cs:20-62](), [src/Engine/Classes/UTexture2D.cs:38-135]()

---

## UTexture Base Class

The `UTexture` class provides core functionality shared by all texture types. Its deserialization behavior changes dramatically based on engine version.

### Key Members

| Member | Type | Engine Version | Description |
|--------|------|----------------|-------------|
| `HasComp` | `bool` | UE1/UE2 (< CompMipsDeprecated) | Indicates compressed mipmaps exist |
| `Mips` | `UArray<LegacyMipMap>?` | UE1/UE2 | Legacy mipmap array |
| `SourceArt` | `UBulkData<byte>` | UE3 | High-resolution source texture data |

### Deserialization Logic

The deserialization path is determined by checking `_Buffer.Version`:

1. **UE3 Path** (`Version >= 300`):
   - Reads `SourceArt` bulk data containing high-resolution texture
   - Skips legacy mipmap deserialization
   - Delegates detailed mipmap handling to derived classes

2. **Legacy Path** (`Version < 300`):
   - Checks `bHasComp` script property
   - If compressed, reads old compressed mipmaps
   - Reads standard `Mips` array of `LegacyMipMap` structures

**Sources:** [src/Engine/Classes/UTexture.cs:20-62]()

### LegacyMipMap Structure

```csharp
public struct LegacyMipMap : IUnrealSerializableClass
{
    public UBulkData<byte> Data;  // Pixel data
    public int USize;              // Width
    public int VSize;              // Height
    public byte UBits;             // Width as power of 2
    public byte VBits;             // Height as power of 2
}
```

The `UBits` and `VBits` fields store the texture dimensions as powers of 2 (e.g., `UBits=8` means `USize=256`).

**Sources:** [src/Engine/Classes/UTexture.cs:118-143]()

---

## UTexture2D: Standard 2D Textures

`UTexture2D` is the most common texture type, used for diffuse maps, normal maps, UI textures, and other 2D image data in UE3 games.

### Core Properties

```mermaid
graph LR
    UTexture2D["UTexture2D Instance"]
    
    subgraph "Dimensions"
        SizeX["SizeX (uint)"]
        SizeY["SizeY (uint)"]
        Format["Format (TextureFormat enum)"]
    end
    
    subgraph "Mipmap Data"
        Mips["Mips (UArray&lt;MipMap2D&gt;)"]
        MipData["Each MipMap2D:<br/>UBulkData&lt;byte&gt; Data<br/>uint SizeX<br/>uint SizeY"]
    end
    
    subgraph "Platform Compression"
        PVRTC["CachedPVRTCMips<br/>(PowerVR iOS)"]
        ATITC["CachedATITCMips<br/>(ATI Android)"]
        ETC["CachedETCMips<br/>(Ericsson Android)"]
        Flash["CachedFlashMipData<br/>(Flash platform)"]
    end
    
    subgraph "Metadata"
        CacheGuid["TextureFileCacheGuid<br/>(UGuid)"]
    end
    
    UTexture2D --> SizeX
    UTexture2D --> SizeY
    UTexture2D --> Format
    UTexture2D --> Mips
    Mips --> MipData
    UTexture2D --> PVRTC
    UTexture2D --> ATITC
    UTexture2D --> ETC
    UTexture2D --> Flash
    UTexture2D --> CacheGuid
```

### MipMap2D Structure

```csharp
public struct MipMap2D : IUnrealSerializableClass
{
    public UBulkData<byte> Data;  // Compressed/uncompressed pixel data
    public uint SizeX;             // Mipmap width
    public uint SizeY;             // Mipmap height
}
```

Each `MipMap2D` represents one mipmap level. The first element in the `Mips` array is the full-resolution texture, and each subsequent element is half the dimensions of the previous.

**Sources:** [src/Engine/Classes/UTexture2D.cs:137-156]()

### Property Displacement

In early UE3 versions, texture properties were serialized inline. Later versions moved them to script properties for more flexible editing:

- **Before `DisplacedUTextureProperties`** (version < 535): `SizeX`, `SizeY`, and `Format` are serialized natively
- **After:** These properties exist only as script properties and are not natively deserialized

**Sources:** [src/Engine/Classes/UTexture2D.cs:50-62]()

### Platform-Specific Compression Formats

UE3 introduced multiple platform-specific texture compression formats to optimize for mobile and console hardware:

| Compression Format | Platform | Version Requirement | Member Name |
|-------------------|----------|---------------------|-------------|
| **PVRTC** | iOS (PowerVR GPU) | >= `AddedPVRTCToUTexture2D` (381) | `CachedPVRTCMips` |
| **ATITC** | Android (ATI GPU) | >= `AddedATITCToUTexture2D` (453) | `CachedATITCMips` |
| **ETC** | Android (Ericsson) | >= `AddedETCToUTexture2D` (511) | `CachedETCMips` |
| **Flash** | Adobe Flash | >= `AddedATITCToUTexture2D` (453) | `CachedFlashMipData` |

Each platform format stores its own complete mipmap chain in the same `MipMap2D` structure. The engine selects the appropriate cached format at runtime based on platform capabilities.

**Sources:** [src/Engine/Classes/UTexture2D.cs:105-134]()

### Texture File Cache GUID

The `TextureFileCacheGuid` (added in version 507) is a unique identifier used by the engine to track texture files on disk. This supports cooking workflows where textures are stored externally to the package file.

**Sources:** [src/Engine/Classes/UTexture2D.cs:93-97]()

---

## UTexture3D: Volumetric Textures

`UTexture3D` represents 3D volumetric textures used for effects like smoke, fog, and procedural materials. Unlike 2D textures, these have depth in addition to width and height.

### Key Differences from UTexture2D

- **Additional Dimension:** `SizeZ` field in each mipmap
- **No Platform Compression:** Does not support PVRTC/ATITC/ETC cached variants
- **Simpler Structure:** No texture file cache GUID or Flash mipmaps

### MipMap3D Structure

```csharp
public struct MipMap3D : IUnrealSerializableClass
{
    public UBulkData<byte> Data;
    public uint SizeX;   // Width
    public uint SizeY;   // Height
    public uint SizeZ;   // Depth
}
```

The volumetric dimension (`SizeZ`) represents the number of slices in the 3D texture. Like 2D mipmaps, each subsequent level halves all three dimensions.

**Sources:** [src/Engine/Classes/UTexture3D.cs:1-66]()

---

## UTextureCube: Cubemap Textures

`UTextureCube` represents cubemap textures used for environment reflections and skyboxes. A cubemap consists of six 2D textures (one for each face of a cube).

### Serialization

The serialization is minimal compared to `UTexture2D`:

- **Early Versions** (< `DisplacedUTextureProperties`): Serializes `SizeX`, `SizeY`, `Format`, and `numMips` natively
- **Later Versions:** Properties moved to script serialization

The actual six face textures are typically stored as separate mipmap chains, but the exact storage format depends on the engine version and is handled internally by the engine.

**Sources:** [src/Engine/Classes/UTextureCube.cs:1-43]()

---

## Render Target Textures

Render targets are special textures that can be dynamically rendered to at runtime, used for effects like mirrors, security cameras, and procedural materials.

### UTextureRenderTarget2D

Standard 2D render target with the same dimension fields as `UTexture2D`:

```csharp
public uint SizeX, SizeY;
```

**Sources:** [src/Engine/Classes/UTextureRenderTarget2D.cs:1-35]()

### UTextureRenderTargetCube

Cubemap render target with the same structure as `UTextureRenderTarget2D` but renders to all six cube faces:

```csharp
public uint SizeX, SizeY;
```

**Sources:** [src/Engine/Classes/UTextureRenderTargetCube.cs:1-35]()

Both render target types serialize their dimensions and format only in early UE3 versions (< `DisplacedUTextureProperties`). In later versions, these properties exist only as script properties.

---

## UTexture2DComposite: Composite Textures

`UTexture2DComposite` represents textures that are procedurally composed from multiple source textures. This class has special deserialization behavior that bypasses `UTexture2D`:

```csharp
protected override void Deserialize()
{
    // Deserialize from UTexture instead of UTexture2D
    if (_Buffer.Version >= 600)
    {
        // Directly calls UTexture.Deserialize() via function pointer
        var ptr = typeof(UTexture).GetMethod(nameof(Deserialize))
            .MethodHandle.GetFunctionPointer();
        var deserializeFunc = Marshal.GetDelegateForFunctionPointer<_Deserialize>(ptr);
        deserializeFunc();
        return;
    }
    
    base.Deserialize();  // Normal UTexture2D path
}
```

This ensures composite textures don't deserialize the standard `UTexture2D` mipmap data, since their pixels are generated procedurally.

**Sources:** [src/Engine/Classes/UTexture2DComposite.cs:1-31]()

---

## Game-Specific Serialization Variants

Several games introduce custom serialization behaviors that diverge from standard Unreal Engine formats. These are handled through preprocessor directives and version checks.

### Borderlands/Battleborn (Gearbox Games)

Gearbox's "Willow" engine branch introduces significant texture system modifications:

```mermaid
graph TD
    Start["UTexture2D.Deserialize()"]
    Check1{"Battleborn && LicenseeVersion >= 47?"}
    Check2{"Borderlands/Battleborn?"}
    
    GbxPath["DeserializeTextureBaseGbx()"]
    GbxDetails["TextureArray structure<br/>Custom mipmap format<br/>TextureType byte<br/>ResourceInterface data"]
    
    ConstantGuid["Serialize constantGuid<br/>(UGuid)"]
    StandardMips["Standard Mips array"]
    
    Start --> Check1
    Check1 -->|Yes| GbxPath
    Check1 -->|No| Check2
    GbxPath --> GbxDetails
    
    Check2 -->|Yes| ConstantGuid
    Check2 -->|No| StandardMips
    ConstantGuid --> StandardMips
```

**Key Changes:**

1. **Constant GUID** (Borderlands, Borderlands 2, Battleborn < 49): Adds a `constantGuid` field before or after mipmaps
2. **TextureBaseGBX** (Battleborn >= 47): Completely different serialization format with:
   - `TextureArray` structure (nested arrays of `MipMap3D`)
   - `TextureType` byte field (2 for 2D, 3 for 3D)
   - `ResourceInterface` data
   - Different GUID placement

**Sources:** [src/Engine/Classes/UTexture.cs:27-40](), [src/Engine/Classes/UTexture.cs:64-117](), [src/Engine/Classes/UTexture2D.cs:71-92]()

### Tera Online

Tera introduces a file source path field for texture assets, likely for an external asset pipeline:

```csharp
if (Package.Build == BuildName.Tera && LicenseeVersion >= 3)
{
    Buffer.Read(out string fileSourcePath);
    Record(nameof(fileSourcePath), fileSourcePath);
}
```

This path string is serialized immediately before the standard mipmap array.

**Sources:** [src/Engine/Classes/UTexture2D.cs:63-70]()

### Version-Specific Skip Paths

Borderlands 2 and Battleborn skip several UDK-era compression format additions:

```csharp
if (Package.Build == BuildName.Borderlands2 || 
    Package.Build == BuildName.Battleborn)
{
    // Missed UDK upgrades - skip ATITC, Flash, and ETC mipmaps
    return;
}
```

This indicates these games forked from UE3 before certain platform compression features were added, or deliberately removed them.

**Sources:** [src/Engine/Classes/UTexture2D.cs:110-117]()

---

## Texture Format Enumeration

The `Format` property (stored in `UBitmapMaterial` or serialized in older versions) indicates the pixel format and compression:

| Common Formats | Description |
|---------------|-------------|
| `PF_DXT1` | BC1 compression, 4:1 ratio, no alpha |
| `PF_DXT3` | BC2 compression, 4:1 ratio, explicit alpha |
| `PF_DXT5` | BC3 compression, 4:1 ratio, interpolated alpha |
| `PF_A8R8G8B8` | Uncompressed 32-bit ARGB |
| `PF_G8` | 8-bit grayscale |
| `PF_NormalMap_LQ` | Low-quality normal map compression |

The actual enumeration is defined in the engine's texture format system and varies by engine version.

**Sources:** [src/Engine/Classes/UTexture2D.cs:59-61](), [src/Engine/Classes/UTexture3D.cs:34-36]()

---

## Bulk Data Management

All texture pixel data is stored using the `UBulkData<byte>` structure, which supports:

- **Inline Storage:** Data stored directly in the package
- **Separate Storage:** Data stored in external `.bin` files
- **Compressed Storage:** Data compressed with zlib or other algorithms
- **Lazy Loading:** Data not loaded until `LoadData()` is called

The bulk data system is documented in detail in the [Object Deserialization](#3.2) page.

**Sources:** [src/Engine/Classes/UTexture.cs:18-19](), [src/Engine/Classes/UTexture2D.cs:16-17]()

---

## Summary: Deserialization Decision Tree

```mermaid
graph TD
    Start["Texture Asset Encountered"]
    CheckType{"Asset Class Type"}
    
    CheckType -->|UTexture2D| T2D["UTexture2D Path"]
    CheckType -->|UTexture3D| T3D["UTexture3D Path"]
    CheckType -->|UTextureCube| TCube["UTextureCube Path"]
    CheckType -->|UTexture2DComposite| TComp["Composite Special Path"]
    CheckType -->|Render Targets| TRT["Render Target Path"]
    
    T2D --> CheckGame{"Game Build"}
    CheckGame -->|Battleborn >= 47| GBX["DeserializeTextureBaseGbx()"]
    CheckGame -->|Tera >= 3| Tera["Read fileSourcePath"]
    CheckGame -->|Standard| Std["Standard UE3 Path"]
    
    Std --> CheckVersion{"Version Check"}
    CheckVersion -->|"< DisplacedUTextureProperties"| InlineDims["Serialize SizeX, SizeY, Format"]
    CheckVersion -->|">= DisplacedUTextureProperties"| SkipDims["Properties from script"]
    
    InlineDims --> ReadMips
    SkipDims --> ReadMips
    Tera --> ReadMips
    
    ReadMips["Read Mips Array"]
    ReadMips --> CheckPlatform{"Platform Mips?"}
    CheckPlatform -->|">= PVRTC version"| PVRTC["Read CachedPVRTCMips"]
    CheckPlatform -->|">= ATITC version"| ATITC["Read CachedATITCMips"]
    CheckPlatform -->|">= ETC version"| ETC["Read CachedETCMips"]
    
    T3D --> T3DDeser["Read SizeX, SizeY<br/>Read Format<br/>Read Mips (with SizeZ)"]
    TCube --> TCubeDeser["Read SizeX, SizeY<br/>Read Format<br/>Read numMips"]
    TRT --> TRTDeser["Read SizeX, SizeY<br/>Read Format<br/>Read numMips"]
    
    TComp --> CompCheck{">= Version 600?"}
    CompCheck -->|Yes| CompSkip["Call UTexture.Deserialize()<br/>Skip UTexture2D data"]
    CompCheck -->|No| CompNormal["Normal UTexture2D path"]
```

**Sources:** All texture class files

---

# Page: Sound and Music Assets

# Sound and Music Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Engine/Classes/USound.cs](src/Engine/Classes/USound.cs)
- [src/Engine/Classes/UTexture.cs](src/Engine/Classes/UTexture.cs)
- [src/Engine/Classes/UTexture2D.cs](src/Engine/Classes/UTexture2D.cs)
- [src/Engine/Classes/UTexture2DComposite.cs](src/Engine/Classes/UTexture2DComposite.cs)
- [src/Engine/Classes/UTexture3D.cs](src/Engine/Classes/UTexture3D.cs)
- [src/Engine/Classes/UTextureCube.cs](src/Engine/Classes/UTextureCube.cs)
- [src/Engine/Classes/UTextureRenderTarget2D.cs](src/Engine/Classes/UTextureRenderTarget2D.cs)
- [src/Engine/Classes/UTextureRenderTargetCube.cs](src/Engine/Classes/UTextureRenderTargetCube.cs)

</details>



## Purpose and Scope

This page documents how UELib handles sound and music assets from Unreal Engine packages. Sound assets represent audio files that are embedded within `.upk`, `.u`, and similar package formats. The library provides deserialization support for reading these assets from packages spanning Unreal Engine 1 through Unreal Engine 2.5, with specialized handling for numerous game-specific implementations.

For information about other asset types, see [Texture Assets](#6.1) and [Font Assets](#6.3). For details on the underlying bulk data serialization system used by sound assets, see [Stream System](#3.1).

**Sources:** [src/Engine/Classes/USound.cs:1-277]()

---

## Class Hierarchy

Sound assets are represented by two primary classes: `USound` for general audio and `UMusic` for music-specific assets in UE1.

```mermaid
graph TB
    UObject["UObject<br/>(Base object class)"]
    USound["USound<br/>Engine.Sound<br/>UE1-UE2.5"]
    UMusic["UMusic<br/>Engine.Music<br/>UE1 only"]
    IUnrealExportable["IUnrealExportable<br/>(Export interface)"]
    
    UObject --> USound
    USound --> UMusic
    USound -.implements.-> IUnrealExportable
    
    subgraph "Serialized Data"
        FileType["FileType: UName<br/>(e.g., 'wav', 'ogg')"]
        RawData["RawData: UBulkData&lt;byte&gt;<br/>(Audio file bytes)"]
        Likelihood["Likelihood: float?<br/>(Selection probability)"]
    end
    
    USound --> FileType
    USound --> RawData
    USound --> Likelihood
```

**Sources:** [src/Engine/Classes/USound.cs:8-275]()

---

## Core Classes

### USound

The `USound` class implements `Engine.Sound` and serves as the primary representation for audio assets in Unreal Engine 1 through 2.5. In Unreal Engine 3, the class was re-branded to `USoundNodeWave`.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `FileType` | `UName` | Audio format identifier (e.g., "wav", "ogg", "mp3") |
| `RawData` | `UBulkData<byte>` | Raw audio file data in its original format |
| `Likelihood` | `float?` | Selection probability for sound groups (game-specific) |
| `ShouldDeserializeOnDemand` | `bool` | Set to `true` to defer loading until explicitly needed |

**Registration:**
- Decorated with `[UnrealRegisterClass]` for automatic type registration
- Build generation range: `BuildGeneration.UE1` to `BuildGeneration.UE2_5`

**Sources:** [src/Engine/Classes/USound.cs:8-47]()

### UMusic

The `UMusic` class extends `USound` specifically for music assets in Unreal Engine 1. It contains no additional properties or methods beyond its base class, serving primarily as a type distinction.

**Registration:**
- Decorated with `[UnrealRegisterClass]` for automatic type registration
- Build generation: `BuildGeneration.UE1` only

**Sources:** [src/Engine/Classes/USound.cs:270-275]()

---

## Data Storage and Format

### File Type Identification

The `FileType` property stores a `UName` reference that identifies the audio file format. This is typically the file extension without the dot (e.g., "wav", "ogg", "mp3"). The file type is used when exporting the asset to determine the appropriate file extension.

**Deserialization:**
```
FileType = _Buffer.ReadNameReference();
```

**Sources:** [src/Engine/Classes/USound.cs:17-29, 120-121]()

### Raw Audio Data

Audio data is stored using the `UBulkData<byte>` structure, which provides efficient serialization for large binary data blocks. The data is stored in its original file format (e.g., WAV, OGG, MP3), not as raw PCM samples. This allows for direct extraction without format conversion.

The `RawData` field stores:
- **ElementData**: Byte array containing the complete audio file
- **StorageSize**: Total size in bytes
- **StorageFlags**: Flags indicating storage location (in package vs. external file)

**Deserialization:**
```
_Buffer.Read(out RawData);
```

**Sources:** [src/Engine/Classes/USound.cs:25, 240-241]()

### Likelihood Metadata

Some games (Devastation, UT2003, UT2004) serialize a `Likelihood` property that represents the probability of this sound being selected when referenced from a sound group. This is a game-specific feature used for randomized sound playback.

**Version Requirements:**
- **Devastation**: `LicenseeVersion >= 6 && LicenseeVersion < 8`
- **UT2003/UT2004**: `LicenseeVersion >= 2`

**Sources:** [src/Engine/Classes/USound.cs:19-23, 226-237]()

---

## Export Capabilities

### IUnrealExportable Interface

`USound` implements the `IUnrealExportable` interface, enabling direct export of audio data to external files.

```mermaid
graph LR
    USound["USound"]
    IUnrealExportable["IUnrealExportable"]
    
    USound -.implements.-> IUnrealExportable
    
    subgraph "Interface Methods"
        ExportableExtensions["ExportableExtensions<br/>Property"]
        CanExport["CanExport()<br/>Method"]
        SerializeExport["SerializeExport()<br/>Method"]
    end
    
    IUnrealExportable --> ExportableExtensions
    IUnrealExportable --> CanExport
    IUnrealExportable --> SerializeExport
    
    subgraph "Export Process"
        CheckData["Check RawData.StorageSize > 0"]
        LoadData["RawData.LoadData()"]
        WriteStream["Write bytes to export stream"]
    end
    
    CanExport --> CheckData
    SerializeExport --> LoadData
    LoadData --> WriteStream
```

**Sources:** [src/Engine/Classes/USound.cs:13, 29, 36-47]()

### Export Methods

**ExportableExtensions**

Returns a list containing the single file type stored in `FileType`. This informs consumers what file extension should be used for export.

```csharp
public IEnumerable<string> ExportableExtensions => new List<string> { FileType };
```

**CanExport()**

Validates that export is possible by checking:
1. Package stream is available (`Package.Stream != null`)
2. Raw data has non-zero size (`RawData.StorageSize > 0`)

**SerializeExport(string desiredExportExtension, Stream exportStream)**

Performs the actual export by:
1. Loading raw data from the package stream via `RawData.LoadData(stream)`
2. Asserting data was successfully loaded
3. Writing all bytes directly to the export stream

**Sources:** [src/Engine/Classes/USound.cs:29, 36-47]()

---

## Deserialization Process

### Standard Deserialization Flow

```mermaid
flowchart TD
    Start["Deserialize()"]
    BaseDeserialize["base.Deserialize()<br/>(UObject)"]
    
    CheckGameBranch{"Game-specific<br/>branch?"}
    
    GameSpecific["Execute game-specific<br/>deserialization logic"]
    StandardPath["Standard deserialization path"]
    
    ReadFileType["Read FileType<br/>(_Buffer.ReadNameReference)"]
    CheckLikelihood{"Game supports<br/>Likelihood?"}
    ReadLikelihood["Read Likelihood<br/>(_Buffer.ReadFloat)"]
    ReadRawData["Read RawData<br/>(_Buffer.Read UBulkData)"]
    
    End["Complete"]
    
    Start --> BaseDeserialize
    BaseDeserialize --> CheckGameBranch
    
    CheckGameBranch -->|SCX, R6RS, HP,<br/>Undying, etc.| GameSpecific
    CheckGameBranch -->|Standard| StandardPath
    
    GameSpecific --> End
    
    StandardPath --> ReadFileType
    ReadFileType --> CheckLikelihood
    CheckLikelihood -->|Yes| ReadLikelihood
    CheckLikelihood -->|No| ReadRawData
    ReadLikelihood --> ReadRawData
    ReadRawData --> End
```

**Sources:** [src/Engine/Classes/USound.cs:49-267]()

### Game-Specific Deserialization

The `USound` class contains extensive conditional compilation directives and version checks to handle game-specific variations. These are necessary because many games customized the sound serialization format.

**Game-Specific Logic Table:**

| Game/Build | Condition | Special Handling |
|------------|-----------|------------------|
| **Splinter Cell X** | `Package.Build == BuildGeneration.SCX` | Custom flags, external .bin file references, lip-sync data paths |
| **Rainbow Six: Raven Shield** | `Package.Build == BuildName.R6RS` | DareEvent/DareGen file type detection, lip-sync data |
| **Harry Potter** | `Package.Build == BuildGeneration.HP` | Sound flags, duration, sample rate, bits per sample, channels |
| **Undying** | `Package.Build == BuildName.Undying` | Extended metadata fields, extra data arrays |
| **Devastation** | `Package.Build == BuildName.Devastation` | Likelihood property (LV 6-7) |
| **UT2003/UT2004** | `Package.Build == BuildName.UT2003/UT2004` | Likelihood property (LV >= 2) |

**Sources:** [src/Engine/Classes/USound.cs:52-265]()

---

## Game-Specific Variations

### Splinter Cell X Format

Splinter Cell X uses a custom sound system with external .bin files and lip-sync data support.

**Key Features:**
- Custom sound flags field (e.g., `0x0100BB00`)
- Boolean flag indicating external binary data (`bBinData`)
- Relative path to external .bin file
- Optional lip-sync data path
- Multiple version checks based on `LicenseeVersion`

**Version Evolution:**

```mermaid
graph TB
    SCX["Splinter Cell X Sound Format"]
    
    subgraph "LicenseeVersion < 31"
        EarlyBinFlag["bBinData (v04)"]
        EarlyPath["Bin file path (v1c)"]
    end
    
    subgraph "LicenseeVersion >= 72"
        V72["Unknown field (v38)<br/>Always 0xFFFFFFFF"]
    end
    
    subgraph "LicenseeVersion >= 81"
        LateBinFlag["bBinData (v40)"]
        LatePath["Bin file path (v48)"]
        LipSync["Lip-sync data path<br/>(conditional)"]
    end
    
    subgraph "LicenseeVersion >= 98"
        V98["UObject reference (v3c)"]
    end
    
    subgraph "LicenseeVersion >= 117"
        V117["Unknown int field (v44)"]
    end
    
    SCX --> EarlyBinFlag
    SCX --> EarlyPath
    SCX --> V72
    SCX --> LateBinFlag
    SCX --> LatePath
    SCX --> LipSync
    SCX --> V98
    SCX --> V117
```

**Sources:** [src/Engine/Classes/USound.cs:52-118]()

### Harry Potter Format

Harry Potter games serialize additional audio metadata directly in the sound object.

**Serialized Fields:**

| Field | Type | Version | Description |
|-------|------|---------|-------------|
| `flags` | `uint` | All | Sound flags |
| `duration` | `float` | All | Duration in seconds |
| `numSamples` | `int` | >= 77 | Total sample count |
| `bitsPerSample` | `int` | >= 78 | Bit depth (8, 16, etc.) |
| `numChannels` | `int` | >= 78 | Channel count (1=mono, 2=stereo) |
| `sampleRate` | `int` | >= 79 | Sample rate in Hz |

**Sources:** [src/Engine/Classes/USound.cs:157-184]()

### Undying Format

Undying includes extended metadata and extra data arrays.

**Serialized Fields:**
- Multiple version-gated integer and float fields (v7c, v74, v6c, v78, v68, v80, v84)
- Unknown fields (`v5c`)
- Variable-length extra data array
- Additional post-RawData fields (`v8c`)

The purpose of these fields is not fully documented in the codebase, indicating they are game-specific extensions.

**Sources:** [src/Engine/Classes/USound.cs:186-265]()

### Rainbow Six: Raven Shield Format

Rainbow Six: Raven Shield uses a file type-based branching system similar to Splinter Cell X.

**File Type Detection:**
- Checks if `FileType == "DareEvent"` or `FileType == "DareGen"`
- If matched, uses custom deserialization with lip-sync support
- Otherwise falls through to standard RawData deserialization

**Sources:** [src/Engine/Classes/USound.cs:122-156]()

---

## Integration with Package System

### On-Demand Deserialization

Sound objects set `ShouldDeserializeOnDemand = true` in their constructor, deferring the loading of audio data until explicitly requested. This optimization prevents loading potentially large audio buffers when only inspecting package metadata.

**Sources:** [src/Engine/Classes/USound.cs:31-34]()

### UBulkData Loading

The `RawData.LoadData(stream)` method is called during export to populate the `ElementData` array. This separates the metadata deserialization (file type, likelihood) from the bulk data loading, enabling efficient package inspection without loading all audio content.

**Sources:** [src/Engine/Classes/USound.cs:44]()

---

## Comparison with Texture Assets

While both sound and texture assets use `UBulkData<byte>` for storage, they differ significantly in their handling:

| Aspect | Sound Assets | Texture Assets |
|--------|--------------|----------------|
| **Format Storage** | Original file format (WAV, OGG) | Engine-specific formats, mipmap chains |
| **UE3 Changes** | Re-branded to `USoundNodeWave` | Evolved to `UTexture2D`, `UTextureCube`, etc. |
| **Export Complexity** | Direct byte copy | Format-dependent, potential conversion |
| **Metadata** | Minimal (file type, likelihood) | Extensive (size, format, compression, mipmaps) |
| **Game Variations** | Extensive custom formats | Moderate variations |

**Sources:** [src/Engine/Classes/USound.cs:1-277](), [src/Engine/Classes/UTexture.cs:1-146]()

---

# Page: Font Assets

# Font Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Core/Classes/UEnumDecompiler.cs](src/Core/Classes/UEnumDecompiler.cs)
- [src/Core/Classes/UMetaData.cs](src/Core/Classes/UMetaData.cs)
- [src/Core/Classes/UTextBufferDecompiler.cs](src/Core/Classes/UTextBufferDecompiler.cs)
- [src/Core/Tables/UImportTableItem.cs](src/Core/Tables/UImportTableItem.cs)
- [src/Core/Tables/UNameTableItem.cs](src/Core/Tables/UNameTableItem.cs)
- [src/Core/Tables/UObjectTableItem.cs](src/Core/Tables/UObjectTableItem.cs)
- [src/Core/Tables/UTableItem.cs](src/Core/Tables/UTableItem.cs)
- [src/Core/Types/UArray.cs](src/Core/Types/UArray.cs)
- [src/Core/Types/UName.cs](src/Core/Types/UName.cs)
- [src/Engine/Classes/UFont.cs](src/Engine/Classes/UFont.cs)
- [src/Engine/Classes/USound.cs](src/Engine/Classes/USound.cs)
- [src/Engine/Classes/UTexture.cs](src/Engine/Classes/UTexture.cs)
- [src/Engine/Classes/UTexture2D.cs](src/Engine/Classes/UTexture2D.cs)
- [src/Engine/Classes/UTexture2DComposite.cs](src/Engine/Classes/UTexture2DComposite.cs)
- [src/Engine/Classes/UTexture3D.cs](src/Engine/Classes/UTexture3D.cs)
- [src/Engine/Classes/UTextureCube.cs](src/Engine/Classes/UTextureCube.cs)
- [src/Engine/Classes/UTextureRenderTarget2D.cs](src/Engine/Classes/UTextureRenderTarget2D.cs)
- [src/Engine/Classes/UTextureRenderTargetCube.cs](src/Engine/Classes/UTextureRenderTargetCube.cs)

</details>



## Purpose and Scope

Font assets in Unreal packages represent bitmap font data used for rendering text in-game. This document covers the `UFont` class, its data structures (`FontCharacter`, `FontPage`), version-dependent deserialization logic, and the character remapping system. Font assets reference texture pages that contain the actual glyph bitmap data.

For information about the texture assets that fonts reference, see [Texture Assets](#6.1). For information about sound assets, see [Sound and Music Assets](#6.2).

**Sources:** [src/Engine/Classes/UFont.cs:1-171]()

---

## UFont Class Structure

The `UFont` class implements the `Engine.Font` type and serves as the primary representation of font assets in Unreal packages. It inherits from `UObject` and contains all data necessary to render text using pre-rasterized character glyphs stored in texture pages.

```mermaid
graph TB
    subgraph "UFont Class"
        UFont["UFont<br/>Engine.Font"]
        
        Characters["Characters<br/>UArray&lt;FontCharacter&gt;<br/>Array of character data"]
        Textures["Textures<br/>UArray&lt;UObject&gt;<br/>References to texture pages"]
        Kerning["Kerning<br/>int<br/>Horizontal spacing adjustment"]
        CharRemap["CharRemap<br/>UMap&lt;ushort, ushort&gt;<br/>Character code mapping"]
        IsRemapped["IsRemapped<br/>bool<br/>Mapping enabled flag"]
    end
    
    subgraph "Base Class"
        UObject["UObject<br/>Base object type"]
    end
    
    subgraph "Referenced Assets"
        UTexture["UTexture objects<br/>Contain glyph bitmaps"]
    end
    
    UObject --> UFont
    UFont --> Characters
    UFont --> Textures
    UFont --> Kerning
    UFont --> CharRemap
    UFont --> IsRemapped
    Textures -.references.-> UTexture
```

**Sources:** [src/Engine/Classes/UFont.cs:10-21]()

### Key Members

| Member | Type | Purpose |
|--------|------|---------|
| `Characters` | `UArray<FontCharacter>` | Array of character glyph definitions with texture coordinates and sizes |
| `Textures` | `UArray<UObject>` | References to texture pages containing character bitmaps |
| `Kerning` | `int` | Global horizontal spacing adjustment between characters |
| `CharRemap` | `UMap<ushort, ushort>` | Maps input character codes to different output codes for custom character sets |
| `IsRemapped` | `bool` | Indicates whether character remapping is active |

The `UFont` class sets `ShouldDeserializeOnDemand = true`, indicating that font data is loaded lazily when accessed rather than during initial package loading.

**Sources:** [src/Engine/Classes/UFont.cs:12-20]()

---

## Font Data Structures

### FontCharacter Structure

The `FontCharacter` struct defines a single character glyph within a font. It specifies the location and dimensions of the character's bitmap within a texture page, enabling efficient texture atlas-based font rendering.

```mermaid
graph LR
    subgraph "FontCharacter Structure"
        StartU["StartU: int<br/>Horizontal start position in texture"]
        StartV["StartV: int<br/>Vertical start position in texture"]
        USize["USize: int<br/>Width of character in pixels"]
        VSize["VSize: int<br/>Height of character in pixels"]
        TextureIndex["TextureIndex: byte<br/>Index into Textures array"]
        VerticalOffset["VerticalOffset: int<br/>Baseline adjustment"]
    end
    
    subgraph "Texture Coordinates"
        StartU
        StartV
    end
    
    subgraph "Dimensions"
        USize
        VSize
    end
    
    subgraph "Positioning"
        TextureIndex
        VerticalOffset
    end
```

**Structure Definition:**

```
FontCharacter {
    StartU: int          // Texture U coordinate (horizontal)
    StartV: int          // Texture V coordinate (vertical)
    USize: int           // Character width in pixels
    VSize: int           // Character height in pixels
    TextureIndex: byte   // Index into font's Textures array
    VerticalOffset: int  // Vertical positioning adjustment
}
```

**Version-Dependent Serialization:**
- `TextureIndex`: Serialized only if version >= `PackageObjectLegacyVersion.FontPagesDisplaced`
- `VerticalOffset`: Serialized only if version >= `PackageObjectLegacyVersion.VerticalOffsetAddedToUFont`

**Sources:** [src/Engine/Classes/UFont.cs:120-169]()

### FontPage Structure (Legacy)

The `FontPage` struct was used in Unreal Engine versions prior to `PackageObjectLegacyVersion.FontPagesDisplaced` (version 122). It groups characters by their associated texture, requiring a conversion step during deserialization for modern representation.

```mermaid
graph TB
    subgraph "Legacy FontPage Structure"
        FontPage["FontPage<br/>Pre-version 122"]
        PageTexture["Texture: UTexture<br/>Single texture for this page"]
        PageCharacters["Characters: UArray&lt;FontCharacter&gt;<br/>All characters in this page"]
    end
    
    subgraph "Modern Representation"
        Characters["Characters: UArray&lt;FontCharacter&gt;<br/>Flattened array with TextureIndex"]
        Textures["Textures: UArray&lt;UObject&gt;<br/>Array of all textures"]
    end
    
    FontPage --> PageTexture
    FontPage --> PageCharacters
    FontPage -.converted to.-> Characters
    FontPage -.converted to.-> Textures
```

During deserialization, legacy `FontPage` data is converted to the modern flat structure by:
1. Extracting each page's texture into the `Textures` array
2. Assigning the page index as the `TextureIndex` for all characters in that page
3. Flattening all characters into a single `Characters` array

**Sources:** [src/Engine/Classes/UFont.cs:28-47](), [src/Engine/Classes/UFont.cs:102-118]()

---

## Version Evolution

Font asset serialization has evolved significantly across Unreal Engine versions, with three major milestones affecting the data structure.

### Deserialization Timeline

```mermaid
graph TD
    Start["Font Deserialization Begins"]
    
    CheckV122{"Version < FontPagesDisplaced<br/>(122)?"}
    CheckV151{"Version < CleanupFonts<br/>(151)?"}
    
    ReadPages["Read UArray&lt;FontPage&gt; pages<br/>Read charactersPerPage<br/>Convert to flat structure"]
    ReadFlat["Read Characters array<br/>Read Textures array"]
    
    CheckEmpty{"pages.Count == 0 &&<br/>charactersPerPage == 0?"}
    ReadFontMeta["Read fontName string<br/>Read fontHeight int"]
    
    CheckKerning{"Version >= KerningAddedToUFont<br/>(123) &&<br/>Version < CleanupFonts?"}
    ReadKerning["Read Kerning int"]
    
    CheckRemap{"Version >= CharRemapAddedToUFont<br/>(150)?"}
    ReadCharRemap["Read CharRemap map"]
    
    CheckRemapped{"Version < CleanupFonts<br/>(151)?"}
    ReadIsRemapped["Read IsRemapped bool"]
    
    Done["Deserialization Complete"]
    
    Start --> CheckV122
    CheckV122 -->|Yes| ReadPages
    CheckV122 -->|No| CheckV151
    
    ReadPages --> CheckEmpty
    CheckEmpty -->|Yes| ReadFontMeta
    CheckEmpty -->|No| CheckKerning
    ReadFontMeta --> CheckKerning
    
    CheckV151 -->|Yes| ReadFlat
    CheckV151 -->|No| CheckKerning
    ReadFlat --> CheckKerning
    
    CheckKerning -->|Yes| ReadKerning
    CheckKerning -->|No| CheckRemap
    ReadKerning --> CheckRemap
    
    CheckRemap -->|Yes| ReadCharRemap
    CheckRemap -->|No| Done
    
    ReadCharRemap --> CheckRemapped
    CheckRemapped -->|Yes| ReadIsRemapped
    CheckRemapped -->|No| Done
    ReadIsRemapped --> Done
```

**Sources:** [src/Engine/Classes/UFont.cs:23-100]()

### Version Milestone Summary

| Version Milestone | Number | Change Description |
|-------------------|--------|-------------------|
| `FontPagesDisplaced` | 122 | Transitioned from `FontPage` structure to flat `Characters` array with `TextureIndex` field |
| `KerningAddedToUFont` | 123 | Added `Kerning` field for global character spacing adjustment |
| `CharRemapAddedToUFont` | 150 | Added `CharRemap` and `IsRemapped` for custom character code mappings |
| `CleanupFonts` | 151 | Removed `IsRemapped` flag and legacy font metadata fields |
| `VerticalOffsetAddedToUFont` | (embedded in character) | Added `VerticalOffset` field to `FontCharacter` for baseline adjustments |

**Sources:** [src/Engine/Classes/UFont.cs:28-99]()

---

## Deserialization Process

The `UFont.Deserialize()` method implements version-dependent logic to handle the evolution of font data formats across Unreal Engine versions. The process adapts to the specific package version to correctly interpret the binary data.

### Pre-FontPagesDisplaced Conversion

When deserializing fonts from packages with version < 122, the legacy `FontPage` structure must be converted to the modern representation:

```mermaid
graph LR
    subgraph "Legacy Format"
        Pages["FontPage[0]<br/>Texture=Tex0<br/>Characters=[A,B,C]"]
        Pages2["FontPage[1]<br/>Texture=Tex1<br/>Characters=[D,E,F]"]
    end
    
    subgraph "Conversion Process"
        Convert["Extract textures<br/>Assign TextureIndex<br/>Flatten characters"]
    end
    
    subgraph "Modern Format"
        Textures["Textures=[Tex0, Tex1]"]
        Characters["Characters=[<br/>A(texIdx=0),<br/>B(texIdx=0),<br/>C(texIdx=0),<br/>D(texIdx=1),<br/>E(texIdx=1),<br/>F(texIdx=1)]"]
    end
    
    Pages --> Convert
    Pages2 --> Convert
    Convert --> Textures
    Convert --> Characters
```

The conversion algorithm:

```
for each page in pages:
    textures.Add(page.Texture)
    for each character in page.Characters:
        character.TextureIndex = page_index
        characters.Add(character)
```

**Sources:** [src/Engine/Classes/UFont.cs:36-47]()

### Empty Font Handling

For legacy fonts where both `pages.Count` and `charactersPerPage` are zero, the deserializer reads two additional metadata fields:
- `fontName` (string): Name identifier for the font
- `fontHeight` (int): Height specification

These fields appear to be remnants of an even older font system and are recorded but not actively used in the modern structure.

**Sources:** [src/Engine/Classes/UFont.cs:49-56]()

### Game-Specific Handling

Duke Nukem Forever (DNF) packages have custom font serialization that is not yet supported. When detected, deserialization exits early to prevent data corruption.

**Sources:** [src/Engine/Classes/UFont.cs:74-79]()

---

## Character Remapping System

The character remapping system allows fonts to define custom mappings between input character codes and the actual character indices stored in the font. This enables specialized character sets, alternate encodings, or efficient packing of sparse character ranges.

### CharRemap Structure

```mermaid
graph TB
    subgraph "Character Remapping"
        Input["Input Character Code<br/>ushort"]
        CharRemap["CharRemap<br/>UMap&lt;ushort, ushort&gt;"]
        Output["Output Character Index<br/>ushort"]
        Characters["Characters Array<br/>Index by output value"]
        Character["FontCharacter<br/>Texture coordinates & size"]
    end
    
    Input -->|"lookup"| CharRemap
    CharRemap -->|"mapped value"| Output
    Output -->|"index into"| Characters
    Characters --> Character
```

**Usage Pattern:**
1. Application provides a character code (e.g., Unicode value)
2. If `IsRemapped` is true, look up the code in `CharRemap`
3. Use the mapped value (or original if not found) as index into `Characters` array
4. Retrieve `FontCharacter` data for rendering

### Serialization Details

The `CharRemap` field is serialized as a `UMap<ushort, ushort>`, which in Unreal's binary format consists of:
- Element count (compact index or int32 depending on version)
- Series of key-value pairs (ushort, ushort)

In versions before `CleanupFonts` (151), the `IsRemapped` boolean flag follows the map to indicate whether remapping should be applied.

**Sources:** [src/Engine/Classes/UFont.cs:81-99]()

---

## Relationship with Texture Assets

Font assets depend on texture assets to store the actual glyph bitmap data. Each `FontCharacter` references a region within a texture through its coordinate and size fields.

### Texture Referencing Architecture

```mermaid
graph TB
    subgraph "UFont"
        Font["UFont Instance"]
        Textures["Textures Array<br/>[Texture0, Texture1, ...]"]
        Characters["Characters Array"]
        
        Char0["FontCharacter[0]<br/>TextureIndex=0<br/>StartU=0, StartV=0<br/>USize=32, VSize=32"]
        Char1["FontCharacter[1]<br/>TextureIndex=0<br/>StartU=32, StartV=0<br/>USize=28, VSize=32"]
        Char2["FontCharacter[2]<br/>TextureIndex=1<br/>StartU=0, StartV=0<br/>USize=30, VSize=32"]
    end
    
    subgraph "Texture Assets"
        Tex0["UTexture (Texture0)<br/>256x256 texture page<br/>Contains glyphs 0-63"]
        Tex1["UTexture (Texture1)<br/>256x256 texture page<br/>Contains glyphs 64-127"]
    end
    
    Font --> Textures
    Font --> Characters
    Characters --> Char0
    Characters --> Char1
    Characters --> Char2
    
    Textures -->|"Index 0"| Tex0
    Textures -->|"Index 1"| Tex1
    
    Char0 -.references.-> Tex0
    Char1 -.references.-> Tex0
    Char2 -.references.-> Tex1
```

### Texture Atlas Coordinate System

Each `FontCharacter` defines a rectangular region within a texture using:
- **StartU, StartV**: Top-left corner coordinates in pixels
- **USize, VSize**: Width and height in pixels
- **TextureIndex**: Which texture in the `Textures` array contains this glyph

The coordinate system origin (0,0) is at the top-left of the texture. This allows multiple glyphs to be packed into a single texture page (texture atlas), reducing draw calls during text rendering.

**Sources:** [src/Engine/Classes/UFont.cs:12-14](), [src/Engine/Classes/UFont.cs:120-169]()

---

## Implementation Details

### UArray Usage

Font assets use the `UArray<T>` generic collection type for storing variable-length arrays. `UArray<T>` extends `List<T>` and provides Unreal-specific serialization support through the `IUnrealSerializableClass` interface.

For font characters:
```
UArray<FontCharacter> Characters
```

The array is deserialized using `_Buffer.Read(out Characters)`, which internally:
1. Reads the array count as a compact index (or int32 in UE3+)
2. Deserializes each `FontCharacter` by calling its `Deserialize()` method
3. Adds each character to the array

**Sources:** [src/Engine/Classes/UFont.cs:12](), [src/Core/Types/UArray.cs:1-108]()

### On-Demand Deserialization

Font assets are marked for on-demand deserialization using `ShouldDeserializeOnDemand = true`. This means:
- Font data is not loaded during initial package scanning
- Data is loaded only when the `UFont` object is explicitly accessed
- Reduces memory usage for packages containing many fonts
- Deserialization occurs via the `UObject.Load()` method

**Sources:** [src/Engine/Classes/UFont.cs:18-21]()

### Version Checking

The deserialization process uses explicit version comparisons against `PackageObjectLegacyVersion` enum values:

```
if (_Buffer.Version < (uint)PackageObjectLegacyVersion.FontPagesDisplaced)
{
    // Legacy format
}
else if (_Buffer.Version < (uint)PackageObjectLegacyVersion.CleanupFonts)
{
    // Intermediate format
}
```

This pattern ensures backward compatibility with older package formats while supporting newer optimized structures.

**Sources:** [src/Engine/Classes/UFont.cs:28-89]()

---

## Summary

Font assets in Unreal packages are represented by the `UFont` class, which contains:
- **Character Definitions**: Array of `FontCharacter` structs with texture coordinates and dimensions
- **Texture References**: Array of `UTexture` objects containing the glyph bitmaps
- **Layout Information**: Kerning value for global character spacing
- **Character Mapping**: Optional `CharRemap` for custom character code translations

The serialization format has evolved significantly across engine versions, requiring version-dependent deserialization logic to handle legacy `FontPage` structures, kerning additions, and character remapping features. Modern fonts use a flattened structure with texture indices, while older fonts required conversion from page-based organization.

**Sources:** [src/Engine/Classes/UFont.cs:1-171]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)

</details>



This document describes the development practices, testing infrastructure, and continuous integration/deployment (CI/CD) pipelines used in the UELib project. It covers how to run tests, interpret test results, monitor performance through benchmarking, and understand the automated workflows that validate code quality.

For information about the core library architecture and how it processes packages, see [Core Architecture](#2). For details on game-specific customization that tests validate, see [Game-Specific Support](#5).

---

## Overview

UELib employs a multi-layered testing strategy consisting of:

1. **Unit and Integration Tests** - MSTest-based test suite that validates package loading and deserialization across 40+ games
2. **Benchmark Suite** - BenchmarkDotNet performance monitoring for critical operations
3. **CI/CD Workflows** - Three GitHub Actions workflows for automated testing, benchmarking, and publishing

The test infrastructure is designed to validate the library's ability to correctly deserialize and decompile packages from a wide range of Unreal Engine versions (UE1 through UE4) and game-specific modifications.

---

## Test Infrastructure

### Test Project Structure

```mermaid
graph TB
    TestProject["Test/Eliot.UELib.Test.csproj<br/>MSTest project"]
    
    subgraph TestCategories["Test Categories"]
        PackageTests["PackageTests.cs<br/>Game-specific package validation"]
        StreamTests["StreamTests<br/>Binary stream operations"]
        UnitTests["Unit Tests<br/>Component-level validation"]
    end
    
    subgraph TestAssets["Test Assets"]
        TestUC1["TestUC1.u<br/>UE1 test package"]
        TestUC2["TestUC2.u<br/>UE2 test package"]
        TestUC3["TestUC3.u<br/>UE3 test package"]
        GamePackages["Real Game Packages<br/>Environment variable path"]
    end
    
    subgraph TestInfra["Test Infrastructure"]
        TestLogService["TestLogService<br/>Test-specific logging"]
        InitTest["InitializeTest<br/>Setup helpers"]
    end
    
    TestProject --> PackageTests
    TestProject --> StreamTests
    TestProject --> UnitTests
    
    PackageTests --> TestUC1
    PackageTests --> TestUC2
    PackageTests --> TestUC3
    PackageTests --> GamePackages
    
    PackageTests -.uses.- TestLogService
    PackageTests -.uses.- InitTest
```

**Sources:** [Test/upk/Builds/PackageTests.cs:1-580]()

### Test Asset Management

The test suite uses two types of test assets:

| Asset Type | Purpose | Location |
|------------|---------|----------|
| Synthetic Test Packages | `TestUC1.u`, `TestUC2.u`, `TestUC3.u` | Embedded in test project |
| Real Game Packages | Full game packages for validation | External directory via `UEGamesTestDirectory` environment variable |

The environment variable `UEGamesTestDirectory` must be set to the root directory containing game packages organized by game title. Tests check for this variable and mark themselves as inconclusive if the required packages are not found.

**Sources:** [Test/upk/Builds/PackageTests.cs:296-301]()

---

## Package Testing System

### TestPackages Method

The core testing logic is implemented in the `TestPackages` method, which accepts multiple parameters to configure test behavior:

```mermaid
flowchart TD
    Start["TestPackages Invoked"] --> EnvCheck{"Environment<br/>variable set?"}
    EnvCheck -->|No| Inconclusive["Mark test as<br/>Inconclusive"]
    EnvCheck -->|Yes| EnumerateFiles["Enumerate *.u, *.upk,<br/>*.uasset files"]
    
    EnumerateFiles --> CheckCount{"Files found?"}
    CheckCount -->|No| Inconclusive
    CheckCount -->|Yes| SetConfig["Set UnrealConfig.SuppressSignature = true"]
    
    SetConfig --> ParallelLoop["Parallel loop<br/>(3 tasks in Release, 1 in Debug)"]
    
    ParallelLoop --> LoadPackage["Create UPackageStream<br/>Open file"]
    LoadPackage --> CreateLinker["new UnrealPackage(stream)<br/>Set BuildTarget if forced"]
    CreateLinker --> Deserialize["linker.Deserialize(stream)"]
    
    Deserialize --> AssertBuild{"BuildName<br/>matches?"}
    AssertBuild -->|Forced build set| AssertForced["Assert forcedBuild == linker.Build.Name"]
    AssertBuild -->|No force| AssertPlatform
    AssertForced --> AssertPlatform{"Platform<br/>matches?"}
    
    AssertPlatform --> CheckCompression{"Compressed<br/>chunks?"}
    CheckCompression -->|Yes| SkipAnalysis["Skip further analysis"]
    CheckCompression -->|No| InitPackage["InitializePackage<br/>Construct | RegisterClasses"]
    
    InitPackage --> LoadObjects["Load all objects<br/>Deserialize bytecode"]
    LoadObjects --> CollectExceptions["Collect exceptions<br/>from failed objects"]
    
    CollectExceptions --> NextFile{"More files?"}
    NextFile -->|Yes| LoadPackage
    NextFile -->|No| AssertNoExceptions["Assert exceptions.Count == 0"]
    
    SkipAnalysis --> NextFile
```

**Sources:** [Test/upk/Builds/PackageTests.cs:285-379]()

### Test Execution Parameters

The `TestPackages` method signature:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `packagesPath` | `string` | Relative path from `UEGamesTestDirectory` |
| `packagesBuild` | `BuildName` | Expected build name for validation |
| `packagesPlatform` | `BuildPlatform` | Expected cooker platform (PC/Console/Mobile) |
| `forcedBuild` | `BuildName` | Override auto-detection with specific build |
| `forcedGeneration` | `BuildGeneration` | Override generation (UE1/UE2/UE3/UE4) |
| `shouldTestSerialization` | `bool` | Enable serialization round-trip testing |

**Sources:** [Test/upk/Builds/PackageTests.cs:285-294]()

### Game-Specific Test Cases

The test suite includes over 40 game-specific test cases decorated with `[DataRow]` attributes:

```mermaid
graph LR
    subgraph UE1["UE1 Games"]
        Unreal["Unreal<br/>BuildName.Unreal1"]
        UT["UnrealTournament<br/>BuildName.UT"]
        Undying["Clive Barker's Undying<br/>BuildName.Undying"]
    end
    
    subgraph UE2["UE2 Games"]
        UT2004["UT2004<br/>BuildName.UT2004"]
        Unreal2["Unreal 2<br/>BuildName.Unreal2"]
        AA2["America's Army 2<br/>BuildName.AA2_2_5/2_6"]
    end
    
    subgraph UE3Willow["UE3 Willow Branch"]
        BL1["Borderlands<br/>BuildName.Borderlands"]
        BL2["Borderlands2<br/>BuildName.Borderlands2"]
        Battleborn["Battleborn<br/>BuildName.Battleborn"]
    end
    
    subgraph UE3Batman["UE3 Batman Branch"]
        Batman1["Batman Asylum<br/>BuildName.Batman1"]
        Batman2["Batman City<br/>BuildName.Batman2"]
        Batman3["Batman Origins<br/>BuildName.Batman3"]
        Batman4["Batman Knight<br/>BuildName.Batman4"]
    end
    
    subgraph UE3Other["Other UE3 Games"]
        GoW["Gears of War 1-3<br/>BuildName.GoW1/2/3"]
        BioShock["BioShock Infinite<br/>BuildName.Bioshock_Infinite"]
        MirrorsEdge["Mirrors Edge<br/>BuildName.MirrorsEdge"]
    end
```

**Sources:** [Test/upk/Builds/PackageTests.cs:12-284]()

### Object Loading and Validation

The `AssertPackage` method performs comprehensive object validation:

```mermaid
flowchart TD
    Start["AssertPackage(linker, exceptions)"] --> Init["InitializePackage<br/>Construct | RegisterClasses"]
    Init -->|Exception| CatchInit["Add NotSupportedException<br/>to exceptions list"]
    Init -->|Success| FilterObjects["Filter export objects<br/>Exclude imports"]
    
    FilterObjects --> SeparateKnown["Separate known objects<br/>from UnknownObject instances"]
    
    SeparateKnown --> LoadKnown["ForEach compatible object:<br/>TryLoadObject()"]
    
    LoadKnown --> CheckStruct{"Object is<br/>UStruct?"}
    CheckStruct -->|Yes| DeserBytecode["ByteCodeManager.Deserialize()"]
    CheckStruct -->|No| NextObject
    
    DeserBytecode -->|Exception| CatchBytecode["Add DeserializationException<br/>Log to TestLogService"]
    DeserBytecode -->|Success| NextObject{"More objects?"}
    
    NextObject -->|Yes| LoadKnown
    NextObject -->|No| CheckUnknown{"UnknownObject<br/>instances?"}
    
    CheckUnknown -->|Yes| LogUnknown["Log count of unrecognized<br/>classes and exports"]
    CheckUnknown -->|No| CollectExceptions
    
    LogUnknown --> CollectExceptions["Collect all obj.ThrownException<br/>from objects"]
    
    CatchInit --> Return
    CatchBytecode --> NextObject
    CollectExceptions --> Return["Return to caller"]
```

**Sources:** [Test/upk/Builds/PackageTests.cs:381-468]()

### Parallel Test Execution

The test suite uses parallel task execution to improve performance:

```csharp
const int maxTasks = 1;  // DEBUG build
const int maxTasks = 3;  // RELEASE build
```

Files are processed in batches of `maxTasks` size, with each batch running concurrently. This balances test execution speed with resource constraints.

**Sources:** [Test/upk/Builds/PackageTests.cs:320-374]()

---

## UDK-Specific Testing

### UDK Version Matrix

The test suite includes a dedicated `TestUDKPackages` method that validates multiple UDK releases, each with different package format versions:

| UDK Release | Package Version | Notable Games |
|-------------|-----------------|---------------|
| UDK-2009-11 | v648 | The Ball |
| UDK-2010-06 | v727 | BioShock Infinite (base) |
| UDK-2011-01 | v805 | Rock of Ages, Tribes, Batman Asylum (base) |
| UDK-2011-06 | v832 | Remember Me, Borderlands 2 (base), Quantum |
| UDK-2012-07 | v860 | Chivalry: Medieval Warfare, Hawken |
| UDK-2015-02 | v868 | Latest supported UDK |

The method tracks unique package versions encountered during testing and logs them for validation:

```
Unique package versions: [648/0,664/0,706/0,727/0,737/0,...]
```

**Sources:** [Test/upk/Builds/PackageTests.cs:470-578]()

---

## CI/CD Pipeline Architecture

### Workflow Overview

```mermaid
graph TB
    subgraph Triggers["Workflow Triggers"]
        PushTrigger["Push to any branch"]
        PRTrigger["Pull Request<br/>open/sync"]
        TagTrigger["Version tag<br/>(X.Y.Z format)"]
        MasterPush["Push to master"]
        ManualDispatch["Manual workflow<br/>dispatch"]
    end
    
    subgraph Workflows["GitHub Actions Workflows"]
        TestWorkflow["test.yml<br/>MSTest runner<br/>ubuntu-latest"]
        BenchWorkflow["benchmark.yml<br/>BenchmarkDotNet<br/>ubuntu-latest"]
        PublishWorkflow["publish.yml<br/>Build & publish<br/>windows-2022"]
    end
    
    subgraph Outputs["Workflow Outputs"]
        TestResults["Test pass/fail<br/>Exception logs"]
        BenchResults["Benchmark results<br/>JSON export<br/>Alert on 200% regression"]
        NuGetPackage["NuGet package<br/>Eliot.UELib.X.Y.Z.nupkg"]
        GitHubArtifact["GitHub artifact<br/>Release attachment"]
        GitHubRelease["GitHub Release<br/>Version page"]
    end
    
    PushTrigger --> TestWorkflow
    PRTrigger --> TestWorkflow
    MasterPush --> BenchWorkflow
    TagTrigger --> PublishWorkflow
    ManualDispatch --> PublishWorkflow
    
    TestWorkflow --> TestResults
    BenchWorkflow --> BenchResults
    PublishWorkflow --> NuGetPackage
    PublishWorkflow --> GitHubArtifact
    PublishWorkflow --> GitHubRelease
```

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

### Test Workflow (test.yml)

The test workflow runs on every push and pull request:

**Trigger Conditions:**
- Push to any branch
- Pull request opened or synchronized

**Execution Steps:**

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `actions/checkout@v6` | Clone repository |
| Setup .NET | `actions/setup-dotnet@v5` | Install .NET 8.0.x SDK |
| Restore | `dotnet restore Test/Eliot.UELib.Test.csproj` | Download dependencies |
| Build | `dotnet build Test/Eliot.UELib.Test.csproj --no-restore` | Compile test project |
| Test | `dotnet test Test/Eliot.UELib.Test.csproj --no-build --verbosity normal` | Execute MSTest suite |

**Runner:** `ubuntu-latest`

**Sources:** [.github/workflows/test.yml:1-29]()

### Benchmark Workflow (benchmark.yml)

The benchmark workflow tracks performance regressions on the master branch:

**Trigger Conditions:**
- Push to master branch only

**Permissions Required:**
```yaml
contents: write      # Store benchmark results
deployments: write   # Update GitHub Pages
```

**Execution Steps:**

| Step | Command | Purpose |
|------|---------|---------|
| Checkout | `actions/checkout@v6` | Clone repository |
| Setup .NET | `actions/setup-dotnet@v5` | Install .NET 8.0.x SDK |
| Run Benchmark | `cd Benchmark && dotnet run -c Release --exporters json --filter '*'` | Execute all benchmarks |
| Store Results | `rhysd/github-action-benchmark@v1` | Archive results, check regression threshold |

**Benchmark Configuration:**

| Setting | Value |
|---------|-------|
| Tool | `benchmarkdotnet` |
| Output File | `Benchmark/BenchmarkDotNet.Artifacts/results/Eliot.UELib.Benchmark.Benchmarks-report-full-compressed.json` |
| Alert Threshold | `200%` (2x regression) |
| Auto-push | `true` |
| Comment on Alert | `true` |

**Runner:** `ubuntu-latest`

**Sources:** [.github/workflows/benchmark.yml:1-34]()

### Publish Workflow (publish.yml)

The publish workflow builds and distributes release packages:

**Trigger Conditions:**
- Tag pushed matching `^[0-9]+\.[0-9]+\.[0-9]+$` (semantic versioning)
- Manual workflow dispatch

**Multi-Job Architecture:**

```mermaid
flowchart LR
    subgraph BuildJob["build job (windows-2022)"]
        Restore["dotnet restore<br/>src/Eliot.UELib.csproj"]
        Build["dotnet build<br/>src/Eliot.UELib.csproj"]
        Pack["dotnet pack<br/>--configuration Release"]
        PublishNuGet["Publish to NuGet<br/>alirezanet/publish-nuget@v3.1.0"]
        UploadArtifact["Upload artifact<br/>actions/upload-artifact@v6"]
    end
    
    subgraph ReleaseJob["release job (ubuntu)"]
        CreateRelease["Create GitHub Release<br/>elgohr/Github-Release-Action@v5"]
    end
    
    Restore --> Build --> Pack --> PublishNuGet --> UploadArtifact
    BuildJob -.runs parallel to.- ReleaseJob
```

**Build Job Steps:**

| Step | Platform | Purpose |
|------|----------|---------|
| Restore | Windows 2022 | Restore NuGet packages |
| Build | Windows 2022 | Compile library |
| Pack | Windows 2022 | Create NuGet package |
| Publish to NuGet | Windows 2022 | Upload to nuget.org |
| Upload Artifact | Windows 2022 | Store package for release |

**Release Job Steps:**

| Step | Platform | Purpose |
|------|----------|---------|
| Create Release | Ubuntu | Create GitHub release page with version tag |

**Environment Variables:**
- `VERSION_STATIC`: Set from `${{ github.ref_name }}` (the tag name)
- `NUGET_KEY`: Secret token from `${{ secrets.NUGET_API_KEY }}`

**Sources:** [.github/workflows/publish.yml:1-70]()

---

## Benchmarking System

### Benchmark Project Structure

The benchmarking system uses BenchmarkDotNet to measure performance-critical operations:

```
Benchmark/
├── Eliot.UELib.Benchmark.csproj
├── Benchmarks.cs                    # Benchmark definitions
└── BenchmarkDotNet.Artifacts/       # Output directory
    └── results/
        └── *-report-full-compressed.json
```

### Benchmark Categories

Typical benchmarks include:

| Benchmark Category | Target Operations | Metrics |
|-------------------|------------------|---------|
| Stream Operations | `UPackageStream.Read*()`, `UPackageStream.Write*()` | Throughput, allocations |
| Package Loading | `UnrealLoader.LoadPackage()` | Time, memory |
| Deserialization | `UObject.Load()`, `UStruct.DeserializeScript()` | Time per object |
| Decompilation | `UClass.Decompile()` | Time per class |

### Regression Detection

The benchmark workflow monitors for performance regressions:

```yaml
alert-threshold: '200%'
comment-on-alert: true
```

If any benchmark result exceeds 200% (2x) of the baseline:
1. A comment is automatically added to the commit
2. The regression is flagged for investigation
3. Historical trend data is available on GitHub Pages

**Sources:** [.github/workflows/benchmark.yml:32-33]()

---

## Debugging and Logging

### Test Logging Infrastructure

While the provided files don't show the full `TestLogService` implementation, the test suite uses it for exception logging:

```csharp
LibServices.LogService.Log($"Script deserialization exception {exception} for {obj.GetReferencePath()}");
```

**Key Logging Points:**

| Location | Purpose |
|----------|---------|
| Package validation start | Log file path being validated |
| Build detection | Log detected build vs. expected build |
| Cooker platform detection | Log detected platform |
| Compressed package detection | Log skipped analysis |
| Bytecode deserialization failure | Log exception with object reference path |
| Unrecognized exports | Log count and class names |

**Sources:** [Test/upk/Builds/PackageTests.cs:330-464]()

### Exception Collection Strategy

The test suite uses a "collect-then-assert" pattern rather than failing immediately:

```mermaid
flowchart TD
    Start["Test execution begins"] --> InitList["exceptions = new List<Exception>()"]
    InitList --> ProcessFiles["Process files in parallel"]
    
    ProcessFiles --> LoadFile["Load and validate file"]
    LoadFile -->|Exception| AddToList["exceptions.Add(exception)"]
    LoadFile -->|Success| NextFile
    AddToList --> NextFile{"More files?"}
    
    NextFile -->|Yes| LoadFile
    NextFile -->|No| FinalAssert["Assert.AreEqual(0, exceptions.Count)"]
    
    FinalAssert -->|Failures exist| OutputAll["Output all collected exceptions<br/>with context"]
```

This approach ensures that:
1. All files in a game directory are tested
2. Multiple failures are reported together
3. Test output provides comprehensive failure information

**Sources:** [Test/upk/Builds/PackageTests.cs:303-378]()

### Debug vs. Release Behavior

The test suite adapts its parallelism based on build configuration:

```csharp
#if DEBUG
    const int maxTasks = 1;  // Single-threaded for debugging
#else
    const int maxTasks = 3;  // Parallel execution for speed
#endif
```

**Debug Configuration Benefits:**
- Sequential execution simplifies debugging
- Easier to trace exception call stacks
- Predictable execution order

**Release Configuration Benefits:**
- Faster test execution (3x parallelism)
- Efficient CI/CD pipeline
- Better resource utilization

**Sources:** [Test/upk/Builds/PackageTests.cs:320-324]()

---

## Branch-Specific Testing

### Willow Branch Validation

The Willow branch (Borderlands series) includes custom tokens that require specific validation:

**Custom Tokens Tested:**
- `AttributeVariableToken` (opcodes 0x59, 0x5B, or 0x5E depending on game version)
- `LetAttributeToken` (opcodes 0x5A, 0x5C, or 0x5F depending on game version)
- `LocalVariableToken<T>` with type-specific opcodes (0x4C-0x50)
- `ScriptConversionConstToken` (opcode 0x5B in Battleborn)

**Custom Property Types:**
- `UByteAttributeProperty`
- `UFloatAttributeProperty`
- `UIntAttributeProperty`

Test cases for Borderlands games validate that these custom classes are correctly registered and deserialized.

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:1-92](), [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-69](), [Test/upk/Builds/PackageTests.cs:81-104]()

### Version Detection Testing

Each test case validates build detection by asserting the detected build name:

```csharp
Console.WriteLine($@"Detected build: {linker.Build} and expected build: {packagesBuild}");

if (forcedBuild != BuildName.Unset)
{
    Assert.AreEqual(forcedBuild, linker.Build.Name);
}
```

This ensures that:
1. Auto-detection correctly identifies game builds
2. Forced build targets override auto-detection
3. Build attributes (see [Build Detection and GameBuild System](#5.1)) are properly configured

**Sources:** [Test/upk/Builds/PackageTests.cs:341-346]()

---

## Running Tests Locally

### Prerequisites

1. .NET 8.0 SDK or later
2. MSTest test runner (included with .NET SDK)
3. (Optional) Game packages directory

### Basic Test Execution

**Run all tests:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj --verbosity normal
```

**Run tests with detailed output:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj --verbosity detailed
```

**Run specific test method:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj --filter "TestPackages"
```

### Game Package Testing

To run tests against real game packages:

**Set environment variable (Windows):**
```powershell
$env:UEGamesTestDirectory = "C:\Games"
```

**Set environment variable (Linux/macOS):**
```bash
export UEGamesTestDirectory="/path/to/games"
```

**Expected directory structure:**
```
$UEGamesTestDirectory/
├── Borderlands/
│   └── *.upk
├── Batman Asylum/
│   └── *.xxx
├── UT2004/
│   └── *.u
└── ...
```

Tests without the environment variable will be marked as `Inconclusive` rather than failing.

**Sources:** [Test/upk/Builds/PackageTests.cs:296-301]()

---

## Contributing Guidelines

### Adding New Game Tests

To add a new game to the test suite:

1. **Add `[DataRow]` attribute** to `TestPackages` or `TestUDKPackages`:
   ```csharp
   [DataRow(@"NewGame\",
       BuildName.NewGame,
       BuildPlatform.PC
   )]
   ```

2. **Register build name** in `BuildName` enum (see [Build Detection and GameBuild System](#5.1))

3. **Create `BuildAttribute`** if version detection is needed

4. **Implement `EngineBranch`** if game has custom serialization (see [Engine Branches](#5.2))

5. **Add custom tokens** if game has modified bytecode (see [Custom Tokens and Properties](#5.4))

### Adding New Benchmarks

To add performance benchmarks:

1. Add method to `Benchmark/Benchmarks.cs`
2. Decorate with `[Benchmark]` attribute
3. Run locally: `cd Benchmark && dotnet run -c Release`
4. Verify results before committing

### Workflow Modifications

When modifying workflows:

1. Test workflow changes on a branch before merging to master
2. Validate YAML syntax using `actionlint` or GitHub's workflow editor
3. Check required secrets are documented if added
4. Verify permissions are minimal for security

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/upk/Builds/PackageTests.cs](Test/upk/Builds/PackageTests.cs)
- [Test/upk/TestUC2/Classes/Labels.uc](Test/upk/TestUC2/Classes/Labels.uc)
- [Test/upk/TestUC2/Make.bat](Test/upk/TestUC2/Make.bat)
- [Test/upk/TestUC2/TestUC2.u](Test/upk/TestUC2/TestUC2.u)
- [src/Branch/UE3/Willow/EngineBranchWillow.cs](src/Branch/UE3/Willow/EngineBranchWillow.cs)
- [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs](src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs)

</details>



## Purpose and Scope

The test suite validates UELib's package deserialization, decompilation, and game-specific customizations across 40+ Unreal Engine titles spanning UE1 through UE4. It ensures correctness of build detection, object loading, bytecode deserialization, and decompilation for diverse engine versions and game-specific modifications.

For continuous integration workflows and performance monitoring, see [CI/CD Pipeline](#7.3) and [Benchmarking](#7.2). For game-specific build detection logic, see [Build Detection and GameBuild System](#5.1). For engine branch customization details, see [Engine Branches](#5.2).

---

## Test Infrastructure

### Framework Components

The test suite uses MSTest as its testing framework and executes against both synthetic test packages and real game packages.

**Key Components:**
- `PackageTests` class: Main test harness in [Test/upk/Builds/PackageTests.cs]()
- Synthetic assets: `TestUC1.u`, `TestUC2.u`, `TestUC3.u` 
- Game packages: Real game files located via `UEGamesTestDirectory` environment variable
- Test infrastructure: `TestLogService`, initialization helpers

**Sources:** [Test/upk/Builds/PackageTests.cs:1-580]()

### Test Execution Model

Tests run in parallel batches to maximize throughput while managing memory. The system uses configurable task parallelism based on build configuration:

- **Debug builds**: Sequential execution (1 task at a time)
- **Release builds**: 3 concurrent tasks

```mermaid
graph LR
    FileBatch["File Batch<br/>(maxTasks files)"] --> Task1["Task 1<br/>Load & Validate"]
    FileBatch --> Task2["Task 2<br/>Load & Validate"]
    FileBatch --> Task3["Task 3<br/>Load & Validate"]
    
    Task1 --> WaitAll["Task.WhenAll<br/>Synchronization"]
    Task2 --> WaitAll
    Task3 --> WaitAll
    
    WaitAll --> NextBatch{"More<br/>batches?"}
    NextBatch -->|Yes| FileBatch
    NextBatch -->|No| Report["Aggregate Results"]
```

**Sources:** [Test/upk/Builds/PackageTests.cs:320-374]()

---

## PackageTests Class

The `PackageTests` class provides comprehensive validation of package loading across different game builds using data-driven testing with MSTest's `[DataRow]` attribute.

### Test Method Signature

The primary test method accepts parameters for flexible test configuration:

```csharp
public async Task TestPackages(
    string packagesPath,              // Relative path from UEGamesTestDirectory
    BuildName packagesBuild,          // Expected build name
    BuildPlatform packagesPlatform,   // Expected cooker platform
    BuildName forcedBuild,            // Override build detection
    BuildGeneration forcedGeneration, // Override generation detection
    bool shouldTestSerialization)     // Enable serialization round-trip test
```

**Sources:** [Test/upk/Builds/PackageTests.cs:285-294]()

### Test Coverage by Engine Generation

The test suite validates packages from over 40 game titles:

| Engine Era | Representative Games | Build Names |
|------------|---------------------|-------------|
| **UE1** | Unreal, Unreal Tournament, Undying, Wheel of Time | `Unreal1`, `UT`, `Undying`, `Default` |
| **UE2** | UT2004, Devastation, America's Army 2.x | `UT2004`, `Devastation`, `AA2_2_5`, `AA2_2_6` |
| **UE2.5** | Republic Commando, Advent Rising, Tom Clancy series | `SWRepublicCommando`, `Advent`, `R6RS`, `SCCT_Offline` |
| **UE3** | Gears of War 1-3, Borderlands 1-2, Batman Arkham series | `GoW1`, `GoW2`, `GoW3`, `Borderlands`, `Borderlands2`, `Batman1`-`Batman4` |
| **UE3 Extended** | Bulletstorm, DCUO, Mirror's Edge, Rocket League | `Bulletstorm`, `DCUO`, `MirrorsEdge`, `RocketLeague` |
| **UE4** | A Hat in Time, Gears of War UE | `AHIT`, `GoWUE` |

**Sources:** [Test/upk/Builds/PackageTests.cs:13-284]()

### UDK Version Testing

A dedicated `TestUDKPackages` method validates multiple UDK (Unreal Development Kit) releases, testing monthly snapshots from November 2009 through February 2015:

Notable UDK releases tested:
- **UDK-2009-11**: v648, includes The Ball (game)
- **UDK-2010-05**: v706, updated The Ball
- **UDK-2010-06**: v727, base for BioShock Infinite
- **UDK-2011-01**: v805, base for Rock of Ages, Tribes, Batman Asylum
- **UDK-2011-06**: v832, base for Remember Me, Borderlands 2
- **UDK-2012-07**: v860, base for Chivalry: Medieval Warfare, Hawken
- **UDK-2015-02**: v868, final tested release

**Sources:** [Test/upk/Builds/PackageTests.cs:470-578]()

---

## Test Execution Flow

The test execution follows a multi-phase pipeline with parallel processing and comprehensive error handling:

```mermaid
flowchart TD
    Start["TestPackages invoked"] --> EnvCheck["Check UEGamesTestDirectory<br/>environment variable"]
    EnvCheck -->|Missing| Inconclusive["Assert.Inconclusive<br/>'Couldn't find directory'"]
    EnvCheck -->|Exists| ScanFiles["Directory.EnumerateFiles<br/>with UnrealLoader.IsUnrealFileExtension"]
    
    ScanFiles -->|Count == 0| NoFiles["Assert.Inconclusive<br/>'Couldn't find any files'"]
    ScanFiles -->|Count > 0| InitCollections["Initialize:<br/>exceptions = List<br/>versions = SortedSet"]
    
    InitCollections --> SetConfig["UnrealConfig.SuppressSignature = true"]
    SetConfig --> BatchLoop["For i=0 to fileCount step maxTasks"]
    
    BatchLoop --> CreateTasks["Create Task.Factory.StartNew<br/>for each file in batch"]
    CreateTasks --> TaskExec["Task execution"]
    
    TaskExec --> OpenStream["UPackageStream(filePath, Read)"]
    OpenStream --> CreateLinker["new UnrealPackage(stream)<br/>BuildTarget = forcedBuild"]
    CreateLinker --> Deserialize["linker.Deserialize(stream)"]
    
    Deserialize --> TrackVersion["versions.Add<br/>(Version << 16 | LicenseeVersion)"]
    TrackVersion --> ValidateBuild["Assert BuildName<br/>matches expected"]
    ValidateBuild --> ValidatePlatform["Assert CookerPlatform<br/>if specified"]
    
    ValidatePlatform --> CheckCompressed{"CompressedChunks<br/>Count > 0?"}
    CheckCompressed -->|Yes| SkipPackage["Console.WriteLine<br/>'Skipping compressed'"]
    CheckCompressed -->|No| CallAssert["AssertPackage(linker, exceptions)"]
    
    CallAssert --> InitPkg["linker.InitializePackage<br/>Construct | RegisterClasses"]
    InitPkg --> AssertObjs["AssertObjects(linker.Objects)"]
    
    AssertObjs --> LoadCompat["Load compatible objects<br/>TryLoadObject"]
    LoadCompat --> TryDeserBC["Trigger bytecode deserialization<br/>UStruct.ByteCodeManager.Deserialize"]
    TryDeserBC --> CollectErrs["Collect obj.ThrownException"]
    CollectErrs --> ReportIncompat["Console.WriteLine<br/>incompatible exports"]
    
    ReportIncompat --> AwaitTasks["await Task.WhenAll(tasks)"]
    SkipPackage --> AwaitTasks
    
    AwaitTasks --> MoreBatches{"i < fileCount?"}
    MoreBatches -->|Yes| BatchLoop
    MoreBatches -->|No| ReportVersions["Console.WriteLine<br/>unique versions"]
    
    ReportVersions --> FinalAssert["Assert.AreEqual(0, exceptions.Count)"]
    
    style CreateLinker fill:#f9f9f9
    style Deserialize fill:#f9f9f9
    style InitPkg fill:#e6f3ff
    style LoadCompat fill:#e6f3ff
    style TryDeserBC fill:#e6f3ff
```

**Sources:** [Test/upk/Builds/PackageTests.cs:285-378](), [Test/upk/Builds/PackageTests.cs:381-468]()

### Key Validation Stages

1. **Environment Validation**: Checks `UEGamesTestDirectory` exists and contains packages
2. **Build Detection**: Validates `linker.Build.Name` against expected `BuildName`
3. **Platform Validation**: Validates `linker.CookerPlatform` for cooked packages
4. **Package Initialization**: Calls `InitializePackage` with `InitFlags.Construct | InitFlags.RegisterClasses`
5. **Object Loading**: Invokes `obj.Load()` for all export objects
6. **Bytecode Deserialization**: Triggers lazy deserialization via `ByteCodeManager.Deserialize()`
7. **Exception Aggregation**: Collects failures without stopping test execution

**Sources:** [Test/upk/Builds/PackageTests.cs:332-399]()

---

## Test Assets

### Synthetic Test Packages

The test suite includes hand-crafted UnrealScript packages designed to exercise specific decompilation scenarios. The `TestUC2` package contains:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Labels` | Control flow decompilation | Switch nesting, if/else, loops, goto, labels |
| `ExprTokens` | Expression token validation | Type conversions, variable references, delegate tokens |
| `DefaultProperties` | Property deserialization | All property types, fixed arrays, structs, enums |
| `ClassDeclarations` | Class structure | Consts, enums, structs, delegates, events, functions, states |
| `Casts` | Type casting operations | All cast token types, dynamic/meta casting |
| `Consts` | Constant declarations | String constant validation |
| `OptionText` | Text metadata | Property text annotations |

**Sources:** [Test/upk/TestUC2/Classes/Labels.uc:1-210]()

### Test Package Compilation

Test packages are compiled using the Unreal Engine 2 toolchain via batch scripts:

```mermaid
graph LR
    SourceFiles["UnrealScript Source<br/>Classes/*.uc"] --> XCopy1["xcopy to<br/>RootDir/projn/Classes/"]
    XCopy1 --> DelOld["del existing<br/>projn.u"]
    DelOld --> UCC["ucc.exe<br/>editor.MakeCommandlet<br/>-EXPORTCACHE -SHOWDEP"]
    UCC --> GeneratedPkg["System/projn.u<br/>compiled package"]
    GeneratedPkg --> XCopy2["xcopy back to<br/>TestUC2.u"]
    
    style SourceFiles fill:#f9f9f9
    style GeneratedPkg fill:#e6f3ff
```

**Build Script Variables:**
- `projn`: `__TestUC2__Temp` (temporary project name)
- `RootDir`: `C:\UT2004` (Unreal Tournament 2004 install)
- `UCCDir`: `%RootDir%\System` (compiler location)

**Sources:** [Test/upk/TestUC2/Make.bat:1-23]()

### Real Game Package Testing

Tests leverage the `UEGamesTestDirectory` environment variable to locate actual game installations. Expected directory structure:

```
%UEGamesTestDirectory%/
├── Borderlands/
│   └── *.upk, *.u
├── Borderlands2/
│   └── *.upk
├── Batman Asylum/
│   └── *.upk, *.xxx
├── UDK-2011-06/
│   └── *.upk
├── Gears of War/
│   └── *.upk
└── ...
```

Tests automatically discover all files with recognized Unreal extensions via `UnrealLoader.IsUnrealFileExtension`.

**Sources:** [Test/upk/Builds/PackageTests.cs:296-316]()

---

## Assertion and Validation

### Object Validation Pipeline

The `AssertObjects` method performs tiered validation:

```mermaid
graph TD
    AllObjects["Export Objects<br/>from linker"] --> Segregate["Segregate by type"]
    
    Segregate --> Compatible["Compatible exports<br/>(not UnknownObject)"]
    Segregate --> Incompatible["Incompatible exports<br/>(UnknownObject)"]
    
    Compatible --> ForEach["For each compatible object"]
    ForEach --> CheckDeser{"DeserializationState<br/>!= 0?"}
    CheckDeser -->|Already loaded| Skip["Skip"]
    CheckDeser -->|Not loaded| CallLoad["obj.Load()"]
    
    CallLoad --> CheckStruct{"Is UStruct with<br/>ByteCodeManager?"}
    CheckStruct -->|Yes| DeserBC["ByteCodeManager.Deserialize()"]
    CheckStruct -->|No| NextObj["Next object"]
    
    DeserBC --> CatchExc["Catch exceptions"]
    CatchExc --> LogExc["Log to LibServices.LogService"]
    LogExc --> AddExc["Add to exceptions list"]
    AddExc --> NextObj
    NextObj --> ForEach
    
    Skip --> NextObj
    
    Incompatible --> CountIncompat["Count incompatible"]
    CountIncompat --> DistinctClasses["Get distinct classes"]
    DistinctClasses --> LogIncompat["Console.WriteLine<br/>unrecognized classes"]
    
    style CallLoad fill:#f9f9f9
    style DeserBC fill:#e6f3ff
    style CatchExc fill:#ffe6e6
```

**Sources:** [Test/upk/Builds/PackageTests.cs:402-467]()

### Exception Collection Strategy

The test suite uses an accumulator pattern for exception handling:

1. **Initialize**: `var exceptions = new List<Exception>()`
2. **Collect**: Add exceptions during object loading without throwing
3. **Aggregate**: Combine exceptions from all packages in batch
4. **Report**: Assert at end with concatenated error messages

Benefits:
- Complete visibility into all failures
- Identifies patterns across multiple packages
- Enables debugging of intermittent issues

**Sources:** [Test/upk/Builds/PackageTests.cs:303-378]()

### Version Tracking

Tests collect unique package version combinations to document format variations:

```csharp
var versions = new SortedSet<uint>();
// During processing:
versions.Add((linker.Summary.Version << 16) | linker.Summary.LicenseeVersion);
// After all packages:
Console.WriteLine($@"Unique package versions: 
    [{string.Join(',', versions.Select(v => $"{(ushort)(v >> 16)}/{(ushort)v}"))}]");
```

Output example: `Unique package versions: [512/29,542/34,610/0]`

**Sources:** [Test/upk/Builds/PackageTests.cs:318-376]()

---

## Control Flow Test Cases

The `Labels.uc` test file provides comprehensive coverage of control flow decompilation:

### Switch Statement Testing

Tests validate proper reconstruction of switch statements with varying nesting and fall-through patterns:

| Test Function | Scenario | Validation Focus |
|---------------|----------|------------------|
| `TestSwitchNesting` | Multiple fall-through cases | Case label placement, break handling |
| `TestIfAndSwitchWithDefaultNesting` | Switch nested in if blocks | Outer nest closure, default case handling |
| `TestIfAndSwitchWithEmptyNesting` | Switch with empty case bodies | Edge case: no statements in cases |
| `TestSwitchAndCaseWithIfNesting` | If nested within case | Inner block closure with break |
| `TestSwitchAndCaseWithLabels` | Goto crossing case boundaries | Label placement, goto target resolution |

**Sources:** [Test/upk/TestUC2/Classes/Labels.uc:5-143]()

### Loop Construct Testing

```mermaid
graph TD
    subgraph "Loop Types"
        ForLoop["TestForLoop<br/>for(i=0; i<0xFF; ++i)"]
        WhileLoop["TestWhileLoop<br/>while(true)"]
        DoUntil["TestDoUntilLoop<br/>do {...} until(true)"]
        ComplexFor["TestForAndIfWithElse<br/>for + nested if/else"]
    end
    
    subgraph "Validation Points"
        LoopLabel["Loop label placement"]
        Initialization["Initialization statement"]
        Condition["Loop condition"]
        Increment["Increment expression"]
        NestedControl["Nested control flow"]
        Continue["continue statement"]
        Break["break statement"]
    end
    
    ForLoop --> Initialization
    ForLoop --> Condition
    ForLoop --> Increment
    ForLoop --> LoopLabel
    
    WhileLoop --> LoopLabel
    WhileLoop --> Condition
    
    DoUntil --> Condition
    
    ComplexFor --> NestedControl
    ComplexFor --> Continue
```

**Sources:** [Test/upk/TestUC2/Classes/Labels.uc:110-245]()

### Label and Goto Validation

**TestSwitchAndCaseWithLabels:**
- Validates goto statement targeting a label within a different case
- Tests label placement after case boundary
- Ensures proper decompilation of complex control flow escape sequences

**TestIfWithGoto:**
- Multi-level if nesting with goto escape from innermost block
- Label placement immediately after nested if blocks
- Subsequent else-block handling after goto target

**TestIfAndWhileLoopLabel:**
- Tests loop label placement after an if/else block
- Validates that loop labels don't interfere with if/else reconstruction

**Sources:** [Test/upk/TestUC2/Classes/Labels.uc:85-219]()

---

## Expression Token Test Cases

### Type Conversion Coverage

The `AllExprTokens` function tests all bytecode tokens for type conversions:

```mermaid
graph LR
    subgraph "Source Types"
        byte1["byte"]
        int1["int"]
        bool1["bool"]
        float1["float"]
        string1["string"]
        name1["name"]
        object1["Object"]
        class1["Class"]
        vector1["Vector"]
        rotator1["Rotator"]
    end
    
    subgraph "Target Types"
        byte2["byte"]
        int2["int"]
        bool2["bool"]
        float2["float"]
        string2["string"]
    end
    
    byte1 --> int2
    byte1 --> bool2
    byte1 --> float2
    byte1 --> string2
    
    int1 --> byte2
    int1 --> bool2
    int1 --> float2
    int1 --> string2
    
    bool1 --> byte2
    bool1 --> int2
    bool1 --> float2
    bool1 --> string2
    
    float1 --> byte2
    float1 --> int2
    float1 --> bool2
    float1 --> string2
    
    string1 --> byte2
    string1 --> int2
    string1 --> bool2
    string1 --> float2
    
    name1 --> bool2
    name1 --> string2
    
    object1 --> bool2
    object1 --> string2
    
    vector1 --> bool2
    vector1 --> string2
    
    rotator1 --> bool2
    rotator1 --> string2
```

Each conversion uses the pattern:
```csharp
assert (\"TokenName" && targetType(sourceVar) == expectedValue);
```

This validates:
- Token deserialization completes without errors
- Decompilation produces correct cast syntax
- Expected values match UnrealScript semantics

**Sources:** [Test/upk/TestUC2/TestUC2.u:1-566]() (embedded comments describe tokens)

### Variable Token Categories

The `VarTokens` function validates three variable reference types:

| Token Type | Test Code | Expected Behavior |
|------------|-----------|-------------------|
| `LocalVariableToken` | `localInt == 0` | Local variable reference |
| `InstanceVariableToken` | `InstanceInt == 0` | Instance member reference |
| `DefaultVariableToken` | `default.InstanceInt == 0` | Class default property reference |

**Sources:** [Test/upk/TestUC2/TestUC2.u:566-573]() (approximate, binary data location)

### Delegate Token Testing

The `DelegateTokens` function validates delegate-related tokens:

```csharp
delegate OnDelegate();
private function InternalOnDelegate();

function DelegateTokens()
{
    OnDelegate();                    // EX_DelegateProperty + call
    OnDelegate = InternalOnDelegate; // Delegate assignment
    OnDelegate = none;               // Delegate clear
}
```

Tests three operations:
1. **Delegate invocation**: Function call through delegate property
2. **Delegate assignment**: Binding function to delegate
3. **Delegate clearing**: Setting delegate to `none`

**Sources:** [Test/upk/TestUC2/TestUC2.u:1-566]() (embedded in binary)

---

## Default Properties Testing

The `DefaultProperties.uc` class validates property default value serialization across all property types:

### Property Type Matrix

| Category | Types | Test Properties | Validation Focus |
|----------|-------|----------------|------------------|
| **Primitives** | `byte`, `int`, `bool`, `float`, `name`, `string` | `Byte`, `Int`, `BoolTrue`, `BoolFalse`, `Float`, `NameProperty`, `String` | Basic value serialization |
| **References** | `Object`, `Class<T>` | `Object`, `MetaClass` | Object reference handling, meta-class templates |
| **Fixed Arrays** | `Type[N]` | `ByteFixedArray[2]`, `IntFixedArray[2]` | Array size validation, element serialization |
| **Core Structs** | `Vector`, `Rotator`, `Guid`, `Plane` | `Vector`, `Rotator`, `Guid`, `Plane` | Standard engine struct types |
| **Advanced Structs** | `Coords`, `Quat`, `Range`, `Scale`, `Color`, `Box`, `Matrix` | Corresponding properties | Complex struct deserialization |
| **Collections** | `array<Type>` | `ByteArray`, `BaseByteArray` | Dynamic array handling |
| **Inline Enums** | `enum { ... }` | `Enum` with values `EEnum1`, `EEnum2`, `EEnum3` | Inline enum declaration |
| **Nested Structs** | `struct { ... }` | `Struct` containing `Struct2` | Struct-within-struct validation |
| **Pointers** | `pointer` | `Pointer` | Pointer type handling |
| **Delegates** | `delegate<T>` | `OnDelegate`, `InternalOnDelegate` | Delegate property and internal implementation |

The nested struct `Struct` contains all property types to validate recursive serialization:

```csharp
var struct sStruct {
    var byte Byte;
    var int Int;
    var float Float;
    var name NameProperty;
    var string String;
    var Object Object;
    var Class<DefaultProperties> MetaClass;
    var byte ByteFixedArray[2];
    var Object.Vector Vector;
    var array<byte> ByteArray;
    var EEnum Enum;
    var struct sStruct2 { var byte Byte; } Struct2;
} Struct;
```

**Sources:** [Test/upk/TestUC2/TestUC2.u:1-566]() (embedded UnrealScript)

---

## Game-Specific Validation

### Engine Branch Testing

Tests implicitly validate custom engine branch behavior through package loading. When a package from a branched game loads, the test verifies:

**Willow Branch (Borderlands series):**
- Custom property types registered: `ByteAttributeProperty`, `FloatAttributeProperty`, `IntAttributeProperty`
- Custom tokens mapped: `AttributeVariableToken`, `LetAttributeToken`
- Version-specific opcode remapping (0x59/0x5A for Borderlands 1, 0x5B/0x5C for GOTYE, 0x5E/0x5F for Borderlands 2)

```mermaid
graph TD
    LoadBL2["Load Borderlands2 package"] --> DetectBuild["Build detection<br/>BuildName.Borderlands2"]
    DetectBuild --> SelectBranch["EngineBranchWillow<br/>selected"]
    SelectBranch --> RegisterTypes["AddClassType calls<br/>ByteAttributeProperty<br/>FloatAttributeProperty<br/>IntAttributeProperty"]
    RegisterTypes --> BuildTokenMap["BuildTokenMap<br/>0x5E = AttributeVariableToken<br/>0x5F = LetAttributeToken"]
    BuildTokenMap --> DeserObject["Deserialize objects<br/>using custom types"]
    DeserObject --> TestValidate["Test validates<br/>no exceptions thrown"]
    
    style DetectBuild fill:#f9f9f9
    style RegisterTypes fill:#e6f3ff
    style BuildTokenMap fill:#e6f3ff
```

**Sources:** [src/Branch/UE3/Willow/EngineBranchWillow.cs:23-90]()

### Custom Token Validation

Tests validate custom token deserialization through bytecode loading:

**Battleborn `ScriptConversionConstToken`:**
- Opcode 0x5B in Battleborn packages
- Complex deserialization with 7 different format variants (opcodes 0-6)
- Variable-length data reading based on opcode
- Null-terminated byte array handling

The test ensures:
1. Token map correctly assigns opcode to `ScriptConversionConstToken` class
2. `Deserialize()` method reads correct byte sequences
3. No exceptions during bytecode stream processing

**Sources:** [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-68]()

---

## Test Configuration

### Environment Variables

**UEGamesTestDirectory:**
- **Purpose**: Root path containing game package directories
- **Format**: Absolute file system path (e.g., `C:\Games\UE`)
- **Required**: For tests against real game packages
- **Behavior if unset**: Tests call `Assert.Inconclusive` with message

**Sources:** [Test/upk/Builds/PackageTests.cs:296-301]()

### Runtime Configuration

Tests modify `UnrealConfig` for optimized execution:

```csharp
UnrealConfig.SuppressSignature = true;
```

This disables package signature validation, significantly improving test performance when loading hundreds of packages.

**Sources:** [Test/upk/Builds/PackageTests.cs:304]()

### Package Initialization Flags

Tests use specific initialization flags:

```csharp
linker.InitializePackage(UnrealPackage.InitFlags.Construct | 
                         UnrealPackage.InitFlags.RegisterClasses);
```

- `Construct`: Creates `UObject` instances for all exports
- `RegisterClasses`: Populates linker's class registry

**Sources:** [Test/upk/Builds/PackageTests.cs:385-386]()

### Conditional Test Execution

Some tests are conditionally disabled or modified:

| Condition | Behavior | Reason |
|-----------|----------|--------|
| `CompressedChunks.Count > 0` | Skip with console message | Compressed packages require decompression |
| Splinter Cell Conviction | Commented out data row | Known format compatibility issues |
| Missing directory | `Assert.Inconclusive` | Game packages not available |
| UE1 packages in UE2 games | Expected build mismatch | Historical: UE2 games often include UE1 packages |

**Sources:** [Test/upk/Builds/PackageTests.cs:217-227](), [Test/upk/Builds/PackageTests.cs:348-349](), [Test/upk/Builds/PackageTests.cs:361-366]()

---

## Test Output and Diagnostics

### Console Output

Tests provide detailed progress and diagnostic information:

```
Validating 127 packages
Validating 'C:\Games\Borderlands\Engine.upk'
Detected build: Borderlands and expected build: Borderlands
Detected cooker platform: PC
Skipping analysis for compressed package 'Startup_int.upk'
Found 3 unrecognized exports in 'Engine'
Found 2 unrecognized classes [CustomShader,CustomTexture]
Unique package versions: [512/29,542/34]
```

**Output Categories:**
1. **Progress**: Package count, current file being validated
2. **Build Detection**: Detected vs. expected build name and platform
3. **Skipped Packages**: Reason for skipping (e.g., compression)
4. **Incompatibilities**: Count of `UnknownObject` instances
5. **Version Summary**: Unique `Version/LicenseeVersion` combinations

**Sources:** [Test/upk/Builds/PackageTests.cs:311-376](), [Test/upk/Builds/PackageTests.cs:457-466]()

### Exception Reporting

Failed tests report aggregated exceptions:

```
Assert.AreEqual failed. Expected:<0>. Actual:<3>. 
3 exceptions:
System.NotSupportedException: 'Engine' package exception
  ---> System.IO.EndOfStreamException: ...
System.NotSupportedException: 'Startup' object exception
  ---> UELib.Core.DeserializationException: ...
System.DeserializationException: Script deserialization exception in Core.Object.Function1
  ---> System.IndexOutOfRangeException: ...
```

Each exception includes:
- Package or object name
- Exception type and message
- Inner exception stack trace
- Object reference path (for object exceptions)

**Sources:** [Test/upk/Builds/PackageTests.cs:378](), [Test/upk/Builds/PackageTests.cs:396-398](), [Test/upk/Builds/PackageTests.cs:432]()

---

## Running Tests

### Prerequisites

1. **.NET 6.0 SDK or later**: Required for test framework
2. **MSTest runner**: Included in Visual Studio Test Explorer or dotnet CLI
3. **Test assets**: `TestUC*.u` files (committed to repository)
4. **Optional game packages**: Set `UEGamesTestDirectory` environment variable

### Execution Methods

**Visual Studio Test Explorer:**
```
Test > Run All Tests
```
Or right-click `PackageTests` class and select "Run Tests"

**dotnet CLI:**
```bash
dotnet test Test/Eliot.UELib.Test.csproj
dotnet test Test/Eliot.UELib.Test.csproj --configuration Release
```

**vstest.console.exe:**
```bash
vstest.console.exe Test/bin/Debug/net6.0/Eliot.UELib.Test.dll
```

### Selective Test Execution

Use test filters to run specific subsets:

```bash
# Run all PackageTests methods
dotnet test --filter "FullyQualifiedName~PackageTests"

# Run only Borderlands tests
dotnet test --filter "DisplayName~Borderlands"

# Run only UDK tests
dotnet test --filter "FullyQualifiedName~TestUDKPackages"

# Run specific game test
dotnet test --filter "DisplayName~TestPackages(\"Borderlands2\\\")"
```

### Setting Up Game Packages

To enable full test coverage:

1. **Set environment variable:**
```powershell
# PowerShell
$env:UEGamesTestDirectory = "C:\Games\UE"

# Command Prompt
set UEGamesTestDirectory=C:\Games\UE
```

2. **Organize game directories:**
```
C:\Games\UE\
├── Borderlands\
│   └── [game files]
├── Batman Asylum\
│   └── [game files]
├── UDK-2011-06\
│   └── [UDK packages]
└── ...
```

3. **Run tests:**
```bash
dotnet test
```

---

## Adding New Tests

### Adding a Game Test Case

To add a new game to the test suite:

1. **Add DataRow attribute** to `TestPackages`:

```csharp
[DataRow(@"NewGame\",
    BuildName.NewGame,
    BuildPlatform.PC
)]
public async Task TestPackages(...)
```

2. **For forced build detection**, add optional parameters:

```csharp
[DataRow(@"NewGame\",
    BuildName.NewGame,          // packagesBuild
    BuildPlatform.PC,           // packagesPlatform
    BuildName.NewGame,          // forcedBuild
    BuildGeneration.UE3         // forcedGeneration
)]
```

3. **Place game packages** in `%UEGamesTestDirectory%\NewGame\`

**Sources:** [Test/upk/Builds/PackageTests.cs:13-284]()

### Creating a New Test Package

To add a new synthetic test package:

1. **Create UnrealScript source:**
```
Test/upk/TestUC4/Classes/NewTestClass.uc
```

2. **Write test cases** targeting specific functionality:
```csharp
class NewTestClass extends Object;

function TestNewFeature()
{
    // Test specific bytecode pattern
    local int result;
    result = ComplexExpression();
    assert(result == expectedValue);
}
```

3. **Create build script** (`Make.bat`):
```batch
@echo off
set projn=__TestUC4__Temp
set RootDir="C:\UT2004"
set UCCDir="%RootDir%\System"
xcopy "%cd%\Classes\" "%RootDir%\%projn%\Classes\" /f /r /y /s /i
cd "%UCCDir%"
ucc.exe editor.MakeCommandlet -ini="%cd%\make.ini"
xcopy "%RootDir%\System\%projn%.u" "%cd%\TestUC4.u" /f /y /r
```

4. **Compile package**:
```bash
cd Test/upk/TestUC4
Make.bat
```

5. **Add to test project** and commit compiled `.u` file

**Sources:** [Test/upk/TestUC2/Make.bat:1-23]()

### Adding Custom Validation Logic

To add specialized validation beyond standard object loading:

1. **Extend AssertPackage method:**

```csharp
private static void AssertPackage(UnrealPackage linker, List<Exception> exceptions)
{
    // Standard initialization...
    linker.InitializePackage(UnrealPackage.InitFlags.Construct |
                             UnrealPackage.InitFlags.RegisterClasses);
    
    // Add custom validation
    if (linker.Build == UnrealPackage.GameBuild.BuildName.CustomGame)
    {
        var specialObject = linker.Objects
            .FirstOrDefault(o => o.Name == "SpecialClass");
        
        if (specialObject == null)
        {
            exceptions.Add(new AssertFailedException(
                "Expected SpecialClass not found in package"));
        }
        else
        {
            // Validate specific properties
            var customProperty = (specialObject as UStruct)?.Variables
                .FirstOrDefault(v => v.Name == "CustomProperty");
            // Additional assertions...
        }
    }
    
    // Standard object loading...
    AssertObjects(linker.Objects.Where(obj => (int)obj > 0));
}
```

2. **Add dedicated test method** for specialized scenarios:

```csharp
[TestMethod]
public void TestCustomGameFeature()
{
    using var stream = new UPackageStream("path/to/package.upk", FileMode.Open);
    using var linker = new UnrealPackage(stream);
    linker.Deserialize(stream);
    
    // Custom validation logic
    Assert.IsTrue(CustomCondition(linker));
}
```

---

## Code Entity Reference

### Primary Test Classes
- `PackageTests`: [Test/upk/Builds/PackageTests.cs:8-580]()
- Test namespace: `Eliot.UELib.Test.Builds`

### Test Methods
- `TestPackages()`: [Test/upk/Builds/PackageTests.cs:285-379]() - Main game test method
- `TestUDKPackages()`: [Test/upk/Builds/PackageTests.cs:568-578]() - UDK-specific tests
- `AssertPackage()`: [Test/upk/Builds/PackageTests.cs:381-468]() - Package validation
- `AssertObjects()`: [Test/upk/Builds/PackageTests.cs:439-467]() - Object validation
- `TryLoadObject()`: [Test/upk/Builds/PackageTests.cs:402-437]() - Individual object loading

### Test Assets
- Binary packages: [Test/upk/TestUC2/TestUC2.u:1-574]()
- UnrealScript source: [Test/upk/TestUC2/Classes/Labels.uc:1-210]()
- Build script: [Test/upk/TestUC2/Make.bat:1-23]()

### Configuration
- Environment variable: `UEGamesTestDirectory`
- Config property: `UnrealConfig.SuppressSignature`
- Init flags: `UnrealPackage.InitFlags.Construct`, `UnrealPackage.InitFlags.RegisterClasses`

### Game-Specific Components
- Willow branch: [src/Branch/UE3/Willow/EngineBranchWillow.cs:9-92]()
- Custom token: [src/Branch/UE3/Willow/Tokens/ScriptConversionConstToken.cs:1-68]()

---

# Page: Benchmarking

# Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [Benchmark/Program.cs](Benchmark/Program.cs)
- [Benchmark/UnrealStreamBenchmark.cs](Benchmark/UnrealStreamBenchmark.cs)
- [Test/upk/TestUC3/Make.bat](Test/upk/TestUC3/Make.bat)
- [src/Core/Types/UColor.cs](src/Core/Types/UColor.cs)
- [src/UnrealScript/PropertyDisplay.cs](src/UnrealScript/PropertyDisplay.cs)

</details>



The benchmarking system provides automated performance monitoring and regression detection for UELib's core operations. This page documents the BenchmarkDotNet integration, available benchmark suites, CI/CD workflow, and performance monitoring capabilities.

For information about testing functional correctness, see [Test Suite](#7.1). For CI/CD pipeline overview, see [CI/CD Pipeline](#7.3).

---

## Overview

UELib uses [BenchmarkDotNet](https://benchmarkdotnet.org/) to measure and track performance of critical operations. The benchmark suite consists of two main categories:

| Benchmark Class | Purpose | Key Operations Measured |
|----------------|---------|------------------------|
| `UnrealStreamBenchmark` | Stream I/O performance | Compact index read/write, string serialization, struct marshaling |
| `UnrealPackageBenchmark` | Package loading performance | Full package deserialization, object construction, table parsing |

Benchmarks run automatically on every push to the `master` branch, storing historical results for regression detection. The system alerts developers when performance degrades by more than 200% compared to previous runs.

**Sources:** [Benchmark/Program.cs:1-13](), [Benchmark/UnrealStreamBenchmark.cs:1-137](), [.github/workflows/benchmark.yml:1-34]()

---

## Benchmark Architecture

```mermaid
graph TB
    subgraph "Benchmark Entry Point"
        Program["Program.cs<br/>Main()"]
    end
    
    subgraph "Benchmark Suites"
        StreamBench["UnrealStreamBenchmark<br/>[BenchmarkCategory('UnrealStream')]"]
        PackageBench["UnrealPackageBenchmark<br/>[BenchmarkCategory('UnrealPackage')]"]
    end
    
    subgraph "Stream Benchmark Methods"
        ReadCompact1["ReadCompactIndex1()<br/>[Benchmark]"]
        WriteCompact1["WriteCompactIndex1()<br/>[Benchmark]"]
        ReadCompact2["ReadCompactIndex2()<br/>[Benchmark]"]
        WriteCompact2["WriteCompactIndex2()<br/>[Benchmark]"]
        ReadCompact3["ReadCompactIndex3()<br/>[Benchmark]"]
        WriteCompact3["WriteCompactIndex3()<br/>[Benchmark]"]
        ReadString["ReadString()<br/>[Benchmark]"]
        WriteString["WriteString()<br/>[Benchmark]"]
        ReadColor["ReadColor()<br/>[Benchmark]"]
        WriteColor["WriteColor()<br/>[Benchmark]"]
        ReadColorMarshal["ReadColorMarshal()<br/>[Benchmark]"]
        WriteColorMarshal["WriteColorMarshal()<br/>[Benchmark]"]
    end
    
    subgraph "Test Infrastructure"
        TestArchive["UnrealTestArchive<br/>Mock package"]
        TestStream["UnrealTestStream<br/>IUnrealStream impl"]
        MemoryStream["MemoryStream<br/>In-memory buffer"]
    end
    
    subgraph "Measured Operations"
        IUnrealStream["IUnrealStream<br/>ReadIndex/WriteIndex<br/>ReadString/WriteString<br/>ReadStruct/WriteStruct<br/>ReadStructMarshal/WriteStructMarshal"]
    end
    
    Program --> StreamBench
    Program --> PackageBench
    
    StreamBench --> ReadCompact1
    StreamBench --> WriteCompact1
    StreamBench --> ReadCompact2
    StreamBench --> WriteCompact2
    StreamBench --> ReadCompact3
    StreamBench --> WriteCompact3
    StreamBench --> ReadString
    StreamBench --> WriteString
    StreamBench --> ReadColor
    StreamBench --> WriteColor
    StreamBench --> ReadColorMarshal
    StreamBench --> WriteColorMarshal
    
    StreamBench --> TestStream
    TestStream --> TestArchive
    TestStream --> MemoryStream
    
    ReadCompact1 --> IUnrealStream
    WriteCompact1 --> IUnrealStream
    ReadCompact2 --> IUnrealStream
    WriteCompact2 --> IUnrealStream
    ReadCompact3 --> IUnrealStream
    WriteCompact3 --> IUnrealStream
    ReadString --> IUnrealStream
    WriteString --> IUnrealStream
    ReadColor --> IUnrealStream
    WriteColor --> IUnrealStream
    ReadColorMarshal --> IUnrealStream
    WriteColorMarshal --> IUnrealStream
```

**Benchmark Architecture**: The benchmark suite runs through `Program.Main()` which executes `BenchmarkRunner.Run<T>()` for each benchmark class. Each benchmark class uses BenchmarkDotNet attributes to mark methods for measurement. The `UnrealStreamBenchmark` class creates a mock environment using `UnrealTestArchive` and `UnrealTestStream` backed by a `MemoryStream`, then measures individual `IUnrealStream` operations in isolation.

**Sources:** [Benchmark/Program.cs:1-13](), [Benchmark/UnrealStreamBenchmark.cs:8-46]()

---

## Stream Benchmarks

The `UnrealStreamBenchmark` class measures performance of low-level stream operations that are executed millions of times during package deserialization. This class is located at [Benchmark/UnrealStreamBenchmark.cs:9-137]().

### Benchmark Setup

The benchmark constructor initializes a test environment with pre-written data:

| Component | Purpose |
|-----------|---------|
| `_ArchiveData` | 20-byte buffer for all test data |
| `_Stream` | `UnrealTestStream` wrapping `MemoryStream` |
| `_ColorPosition` | Saved position of serialized `UColor` struct |
| `_CompactIndexPosition1/2/3` | Saved positions of 1-byte, 2-byte, and 3-byte compact indices |
| `_StringPosition` | Saved position of serialized string |

**Sources:** [Benchmark/UnrealStreamBenchmark.cs:11-46]()

### Compact Index Benchmarks

Compact indices are variable-length integers used extensively throughout Unreal packages for table indices and counts. The benchmark measures all three size variants:

```mermaid
graph LR
    subgraph "Compact Index Sizes"
        OneByteCompact["1-byte compact<br/>Value: 0x40 - 1<br/>Range: 0-63"]
        TwoByteCompact["2-byte compact<br/>Value: 0x40 + 0x80 - 1<br/>Range: 64-16,447"]
        ThreeByteCompact["3-byte compact<br/>Value: 0x40 + 0x80 + 0x80 - 1<br/>Range: 16,448-2,113,663"]
    end
    
    subgraph "Benchmark Methods"
        Read1["ReadCompactIndex1()"]
        Write1["WriteCompactIndex1()"]
        Read2["ReadCompactIndex2()"]
        Write2["WriteCompactIndex2()"]
        Read3["ReadCompactIndex3()"]
        Write3["WriteCompactIndex3()"]
    end
    
    OneByteCompact --> Read1
    OneByteCompact --> Write1
    TwoByteCompact --> Read2
    TwoByteCompact --> Write2
    ThreeByteCompact --> Read3
    ThreeByteCompact --> Write3
```

**Compact Index Benchmark Coverage**: Each compact index size has dedicated read and write benchmarks. The test values are chosen to sit at the upper boundary of each size class to ensure the benchmarks measure worst-case performance within each category.

**Sources:** [Benchmark/UnrealStreamBenchmark.cs:18-88]()

### String Serialization Benchmarks

String read and write operations measure the performance of the variable-length string format used in Unreal packages:

- `ReadString()` - Deserializes length-prefixed string at [Benchmark/UnrealStreamBenchmark.cs:91-95]()
- `WriteString()` - Serializes length-prefixed string at [Benchmark/UnrealStreamBenchmark.cs:98-102]()

**Sources:** [Benchmark/UnrealStreamBenchmark.cs:23-24, 91-102]()

### Struct Serialization Benchmarks

The benchmark compares two approaches to struct serialization using the `UColor` type:

| Method | Implementation | File Location |
|--------|----------------|---------------|
| `ReadColor()` / `WriteColor()` | Field-by-field serialization via `IUnrealSerializableClass.Deserialize()` | [Benchmark/UnrealStreamBenchmark.cs:105-116]() |
| `ReadColorMarshal()` / `WriteColorMarshal()` | Marshal-based bulk copy using `StructLayout` | [Benchmark/UnrealStreamBenchmark.cs:124-135]() |

Historical benchmark results show marshal-based reading is approximately 2.4x faster (16.06ns vs 38.17ns), as documented in the inline comment at [Benchmark/UnrealStreamBenchmark.cs:119-122](). However, marshal-based writing remains slower due to additional overhead.

**Sources:** [Benchmark/UnrealStreamBenchmark.cs:15-16, 44-46, 105-135](), [src/Core/Types/UColor.cs:1-51]()

---

## Package Benchmarks

The `UnrealPackageBenchmark` class measures end-to-end performance of loading and deserializing complete Unreal packages. While not shown in the provided file excerpts, this benchmark class runs through `BenchmarkRunner.Run<UnrealPackageBenchmark>()` in [Benchmark/Program.cs:9]().

This benchmark measures:
- Full package load time from disk
- Name/Import/Export table deserialization
- Object construction and linking
- Property deserialization across all object types
- Bytecode deserialization for `UStruct` objects

**Sources:** [Benchmark/Program.cs:9]()

---

## CI/CD Integration

```mermaid
graph TB
    subgraph "Trigger"
        PushMaster["git push origin master"]
    end
    
    subgraph "GitHub Actions Workflow"
        WorkflowFile[".github/workflows/benchmark.yml"]
        
        subgraph "Job: benchmark"
            Runner["runs-on: ubuntu-latest"]
            
            subgraph "Steps"
                Checkout["actions/checkout@v6"]
                SetupDotNet["actions/setup-dotnet@v5<br/>dotnet-version: 8.0.x"]
                RunBenchmark["dotnet run -c Release<br/>--exporters json<br/>--filter '*'"]
                StoreResults["rhysd/github-action-benchmark@v1"]
            end
        end
    end
    
    subgraph "BenchmarkDotNet Output"
        ResultsFile["BenchmarkDotNet.Artifacts/results/<br/>Eliot.UELib.Benchmark.Benchmarks-report-full-compressed.json"]
    end
    
    subgraph "GitHub Action Benchmark"
        Tool["tool: 'benchmarkdotnet'"]
        AutoPush["auto-push: true"]
        AlertThreshold["alert-threshold: '200%'"]
        CommentOnAlert["comment-on-alert: true"]
    end
    
    subgraph "Outputs"
        HistoricalData["Historical benchmark data<br/>stored in gh-pages branch"]
        Alert["GitHub comment if regression > 200%"]
    end
    
    PushMaster --> WorkflowFile
    WorkflowFile --> Runner
    Runner --> Checkout
    Checkout --> SetupDotNet
    SetupDotNet --> RunBenchmark
    RunBenchmark --> ResultsFile
    ResultsFile --> StoreResults
    
    StoreResults --> Tool
    StoreResults --> AutoPush
    StoreResults --> AlertThreshold
    StoreResults --> CommentOnAlert
    
    Tool --> HistoricalData
    AutoPush --> HistoricalData
    AlertThreshold --> Alert
    CommentOnAlert --> Alert
```

**CI/CD Benchmark Flow**: The benchmark workflow triggers on every push to the `master` branch. It runs benchmarks in Release mode with JSON export, then uses the `rhysd/github-action-benchmark` GitHub Action to store results and detect regressions. If any benchmark shows >200% degradation, the action posts a comment to alert maintainers.

### Workflow Configuration

The benchmark workflow is defined at [.github/workflows/benchmark.yml:1-34]() with the following key settings:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Trigger | `push: branches: [master]` | Run on every master commit |
| Runner | `ubuntu-latest` | Consistent Linux environment |
| .NET SDK | `8.0.x` | Match production target framework |
| Benchmark Args | `-c Release --exporters json --filter '*'` | Release optimizations, JSON output, all benchmarks |
| Tool | `benchmarkdotnet` | Parse BenchmarkDotNet JSON format |
| Alert Threshold | `200%` | Alert on 2x or greater regression |
| Auto Push | `true` | Automatically commit results to gh-pages |
| Comment on Alert | `true` | Post GitHub comment on regression |

**Sources:** [.github/workflows/benchmark.yml:1-34]()

### Result Storage

Benchmark results are stored in the `gh-pages` branch by the `rhysd/github-action-benchmark` action. The output file path is:

```
Benchmark/BenchmarkDotNet.Artifacts/results/Eliot.UELib.Benchmark.Benchmarks-report-full-compressed.json
```

This JSON file contains:
- Mean execution time for each benchmark
- Standard deviation and error margins
- Memory allocation statistics
- Comparison with previous runs
- Full statistical analysis from BenchmarkDotNet

**Sources:** [.github/workflows/benchmark.yml:29]()

---

## Running Benchmarks Locally

Developers can run benchmarks locally to test performance changes before pushing to master.

### Basic Execution

From the repository root:

```bash
cd Benchmark
dotnet run -c Release
```

This executes both `UnrealPackageBenchmark` and `UnrealStreamBenchmark` through the `BenchmarkRunner` at [Benchmark/Program.cs:9-10]().

### Advanced Options

BenchmarkDotNet supports various command-line options:

```bash
# Run specific benchmark class
dotnet run -c Release --filter '*UnrealStreamBenchmark*'

# Run specific methods
dotnet run -c Release --filter '*CompactIndex*'

# Export results in multiple formats
dotnet run -c Release --exporters json html markdown

# Dry run without actual benchmarking
dotnet run -c Release --list
```

### Interpreting Results

BenchmarkDotNet outputs a summary table with the following columns:

| Column | Meaning |
|--------|---------|
| Method | Benchmark method name |
| Mean | Average execution time |
| Error | Half of 99.9% confidence interval |
| StdDev | Standard deviation of measurements |
| Allocated | Memory allocated per operation |

Look for:
- **Mean time changes** - Direct performance comparison
- **High StdDev** - Indicates inconsistent performance
- **Allocated memory** - Tracks allocation overhead

**Sources:** [Benchmark/Program.cs:1-13](), [.github/workflows/benchmark.yml:22]()

---

## Performance Monitoring Strategy

### Regression Detection

The CI/CD pipeline implements a 200% alert threshold at [.github/workflows/benchmark.yml:32](). This means:

- **No alert**: Performance within 2x of baseline
- **Alert triggered**: Method takes >2x longer than previous run
- **Action taken**: GitHub comment posted with details

This threshold is intentionally permissive to avoid false positives from environmental variance in CI runners while catching significant regressions.

### Historical Tracking

```mermaid
graph LR
    subgraph "Commit Timeline"
        Commit1["Commit A<br/>Baseline"]
        Commit2["Commit B<br/>+5% slower"]
        Commit3["Commit C<br/>+10% slower"]
        Commit4["Commit D<br/>+220% slower"]
    end
    
    subgraph "Benchmark Results"
        Result1["Mean: 50ns"]
        Result2["Mean: 52.5ns"]
        Result3["Mean: 55ns"]
        Result4["Mean: 110ns"]
    end
    
    subgraph "Alert System"
        NoAlert1["No alert<br/>5% change"]
        NoAlert2["No alert<br/>10% change"]
        Alert["ALERT<br/>220% change"]
    end
    
    Commit1 --> Result1
    Commit2 --> Result2
    Commit3 --> Result3
    Commit4 --> Result4
    
    Result1 --> NoAlert1
    Result2 --> NoAlert2
    Result3 --> NoAlert2
    Result4 --> Alert
```

**Historical Regression Detection**: The `github-action-benchmark` action compares each run against the previous commit's results. Small performance degradations accumulate without triggering alerts, but sudden large regressions (>200%) immediately alert maintainers. This allows gradual optimizations while catching accidental performance bugs.

**Sources:** [.github/workflows/benchmark.yml:27-33]()

---

## Best Practices

### When Adding New Benchmarks

1. **Use the `[Benchmark]` attribute** on methods to include them in measurement
2. **Use the `[BenchmarkCategory]` attribute** to group related benchmarks
3. **Minimize setup overhead** - Use constructor for one-time initialization
4. **Isolate operations** - Benchmark one operation per method
5. **Use realistic data** - Mirror production workload characteristics

### When Investigating Regressions

1. **Run locally** - Reproduce the regression outside CI
2. **Compare commits** - Use `git bisect` to find the introducing commit
3. **Profile with tools** - Use dotTrace or PerfView for detailed analysis
4. **Check allocations** - Unexpected allocations often indicate the problem
5. **Validate fixes** - Ensure benchmark returns to baseline after fix

**Sources:** [Benchmark/UnrealStreamBenchmark.cs:9, 48-136]()

---

## Related Pages

- [Test Suite](#7.1) - Functional testing infrastructure
- [CI/CD Pipeline](#7.3) - Complete GitHub Actions workflow overview
- [Logging and Debugging](#7.4) - Runtime diagnostics and troubleshooting
- [Stream System](#3.1) - Details on `IUnrealStream` implementations being benchmarked

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for UELib. The pipeline consists of three GitHub Actions workflows that automate testing, performance monitoring, and package distribution. For information about the test suite itself, see [Test Suite](#7.1). For details on benchmarking methodology, see [Benchmarking](#7.2).

## Overview

The CI/CD pipeline implements three automated workflows:

| Workflow | File | Trigger | Purpose | Platform |
|----------|------|---------|---------|----------|
| Test | `test.yml` | Push, Pull Request | Validate functionality | Ubuntu |
| Benchmark | `benchmark.yml` | Push to master | Monitor performance | Ubuntu |
| Publish | `publish.yml` | Version tag, Manual | Distribute package | Windows + Ubuntu |

Each workflow serves a distinct role in maintaining code quality and distributing releases. The test workflow provides rapid feedback on every code change, the benchmark workflow tracks performance regressions on the main branch, and the publish workflow automates release distribution when version tags are created.

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Git Push<br/>(Any Branch)"]
        PR["Pull Request<br/>(Open/Sync)"]
        MasterPush["Push to Master"]
        Tag["Version Tag<br/>(X.Y.Z format)"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Workflows"
        TestWorkflow["test.yml<br/>Test Solution"]
        BenchmarkWorkflow["benchmark.yml<br/>Benchmark"]
        PublishWorkflow["publish.yml<br/>Build .NET and Publish"]
    end
    
    subgraph "Test Job"
        TestSetup["Setup .NET 8.0.x<br/>Ubuntu"]
        TestRestore["Restore Dependencies<br/>Test/Eliot.UELib.Test.csproj"]
        TestBuild["Build Test Project<br/>--no-restore"]
        TestRun["Run Tests<br/>dotnet test --no-build"]
    end
    
    subgraph "Benchmark Job"
        BenchSetup["Setup .NET 8.0.x<br/>Ubuntu"]
        BenchRun["Run Benchmark<br/>cd Benchmark && dotnet run -c Release"]
        BenchStore["Store Results<br/>github-action-benchmark@v1"]
        BenchAlert["Alert on Regression<br/>threshold: 200%"]
    end
    
    subgraph "Publish Jobs"
        BuildJob["Build Job<br/>Windows 2022"]
        ReleaseJob["Release Job<br/>Ubuntu"]
    end
    
    subgraph "Build Steps"
        PubSetup["Setup .NET 8.0.x"]
        PubRestore["Restore<br/>src/Eliot.UELib.csproj"]
        PubBuild["Build Library"]
        PubPack["Pack NuGet<br/>--configuration Release"]
        PubNuGet["Publish to NuGet<br/>alirezanet/publish-nuget@v3.1.0"]
        PubArtifact["Upload Artifact<br/>actions/upload-artifact@v6"]
    end
    
    subgraph "Release Steps"
        CreateRelease["Create GitHub Release<br/>elgohr/Github-Release-Action@v5"]
    end
    
    subgraph "Outputs"
        TestResults["Test Pass/Fail"]
        BenchData["Performance Data<br/>JSON Report"]
        NuGetPkg["NuGet Package<br/>Eliot.UELib.X.Y.Z.nupkg"]
        GitHubRelease["GitHub Release<br/>Version Artifacts"]
    end
    
    Push --> TestWorkflow
    PR --> TestWorkflow
    MasterPush --> BenchmarkWorkflow
    Tag --> PublishWorkflow
    Manual --> PublishWorkflow
    
    TestWorkflow --> TestSetup
    TestSetup --> TestRestore
    TestRestore --> TestBuild
    TestBuild --> TestRun
    TestRun --> TestResults
    
    BenchmarkWorkflow --> BenchSetup
    BenchSetup --> BenchRun
    BenchRun --> BenchStore
    BenchStore --> BenchAlert
    BenchAlert --> BenchData
    
    PublishWorkflow --> BuildJob
    PublishWorkflow --> ReleaseJob
    
    BuildJob --> PubSetup
    PubSetup --> PubRestore
    PubRestore --> PubBuild
    PubBuild --> PubPack
    PubPack --> PubNuGet
    PubNuGet --> PubArtifact
    PubArtifact --> NuGetPkg
    
    ReleaseJob --> CreateRelease
    CreateRelease --> GitHubRelease
```

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

## Test Workflow

The test workflow (`test.yml`) runs on every push and pull request to validate code changes. It executes the MSTest-based test suite against the library.

### Trigger Conditions

The workflow activates on:
- Any push to any branch
- Pull request events (open, synchronize)

The commented-out branch filters at [.github/workflows/test.yml:5-7]() indicate these triggers previously targeted only the master branch but now run on all branches for comprehensive coverage.

### Execution Steps

The workflow runs on `ubuntu-latest` and performs:

1. **Checkout**: Retrieves repository code using `actions/checkout@v6`
2. **Setup .NET**: Installs .NET 8.0.x SDK using `actions/setup-dotnet@v5`
3. **Restore**: Resolves dependencies for `Test/Eliot.UELib.Test.csproj`
4. **Build**: Compiles the test project with `--no-restore` flag
5. **Test**: Executes tests with `dotnet test --no-build --verbosity normal`

The `--no-restore` and `--no-build` flags optimize execution by preventing redundant operations across steps.

### Platform Selection

The workflow uses Ubuntu for testing because:
- The library targets cross-platform .NET Standard/Core
- Ubuntu runners are faster and more cost-effective than Windows
- Test execution does not require Windows-specific features

**Sources:** [.github/workflows/test.yml:1-29]()

## Benchmark Workflow

The benchmark workflow (`benchmark.yml`) monitors performance regressions by running BenchmarkDotNet benchmarks on every commit to the master branch.

### Trigger Conditions

The workflow executes only on:
- Push events to the `master` branch

This restriction prevents benchmark noise from feature branches and ensures performance tracking reflects only production-ready code.

### Execution Steps

The workflow runs on `ubuntu-latest` and performs:

1. **Checkout**: Retrieves repository code
2. **Setup .NET**: Installs .NET 8.0.x SDK
3. **Run Benchmark**: Executes `cd Benchmark && dotnet run -c Release --exporters json --filter '*'`
4. **Store Results**: Uses `rhysd/github-action-benchmark@v1` to persist benchmark data

### Performance Tracking

The benchmark results are stored and tracked over time using the `github-action-benchmark` action. Key configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `tool` | `benchmarkdotnet` | Specifies BenchmarkDotNet output format |
| `output-file-path` | `Benchmark/BenchmarkDotNet.Artifacts/results/Eliot.UELib.Benchmark.Benchmarks-report-full-compressed.json` | Location of JSON benchmark report |
| `auto-push` | `true` | Automatically commits benchmark data |
| `alert-threshold` | `200%` | Alerts if performance degrades by 2x |
| `comment-on-alert` | `true` | Posts comment on commit if threshold exceeded |

The 200% threshold means the workflow will alert if any benchmark takes twice as long as the historical baseline, indicating a significant performance regression.

### Permissions

The workflow requires specific permissions at [.github/workflows/benchmark.yml:7-9]():
- `contents: write` - To push benchmark data to repository
- `deployments: write` - To create GitHub deployments for tracking

**Sources:** [.github/workflows/benchmark.yml:1-34]()

## Publish Workflow

The publish workflow (`publish.yml`) builds and distributes the library package when a version tag is created. It consists of two parallel jobs: `build` and `release`.

### Trigger Conditions

The workflow activates on:
- **Tag Push**: Tags matching the pattern `^[0-9]+\.[0-9]+\.[0-9]+$` (semantic versioning)
- **Manual Dispatch**: Via the GitHub Actions UI using `workflow_dispatch`

The tag pattern at [.github/workflows/publish.yml:6-7]() ensures only properly formatted version tags (e.g., `1.2.3`) trigger automatic publishing.

### Build Job

The build job runs on `windows-2022` and handles compilation and NuGet publishing.

#### Platform Selection

The build job uses Windows because:
- .NET SDK packaging on Windows produces more reliable NuGet packages
- Historical compatibility with existing release processes
- The publish action `alirezanet/publish-nuget@v3.1.0` is optimized for Windows

#### Execution Steps

```mermaid
graph LR
    Checkout["actions/checkout@v6"] --> Setup["Setup .NET 8.0.x<br/>actions/setup-dotnet@v5"]
    Setup --> Install["dotnet restore<br/>src/Eliot.UELib.csproj"]
    Install --> Build["dotnet build<br/>src/Eliot.UELib.csproj"]
    Build --> Restore2["dotnet restore<br/>(repeated)"]
    Restore2 --> Pack["dotnet pack<br/>--configuration Release"]
    Pack --> PubNuGet["Publish to NuGet<br/>alirezanet/publish-nuget@v3.1.0"]
    PubNuGet --> PubGitHub["Upload Artifact<br/>actions/upload-artifact@v6"]
```

**Notable Steps:**

1. **Install** and **Restore**: The workflow performs `dotnet restore` twice at [.github/workflows/publish.yml:26-27]() and [.github/workflows/publish.yml:32-33](). This appears redundant but ensures dependencies are resolved before both build and pack operations.

2. **Pack**: Creates the NuGet package with Release configuration at [.github/workflows/publish.yml:38-39]()

3. **Publish to NuGet**: Uses the `alirezanet/publish-nuget@v3.1.0` action at [.github/workflows/publish.yml:44-50]() with:
   - `PROJECT_FILE_PATH`: `src/Eliot.UELib.csproj`
   - `VERSION_STATIC`: Uses `${{ github.ref_name }}` to extract version from tag
   - `NUGET_KEY`: API key stored in GitHub secrets

4. **Upload Artifact**: Publishes the NuGet package to GitHub workflow artifacts at [.github/workflows/publish.yml:52-56]()

#### Commented-Out Steps

Two steps are commented out:
- Test execution at [.github/workflows/publish.yml:35-36]()
- Direct `dotnet nuget push` at [.github/workflows/publish.yml:41-42]()

These were replaced by the dedicated publish action, which handles versioning and push operations more reliably.

### Release Job

The release job runs on `ubuntu` and creates a GitHub Release for the version tag.

#### Execution Steps

The job executes a single step:
- **Create Release**: Uses `elgohr/Github-Release-Action@v5` at [.github/workflows/publish.yml:64-69]() to create a GitHub Release with:
  - `title`: Set to `${{ github.ref_name }}` (the version tag)
  - `GH_TOKEN`: Uses `${{ secrets.GITHUB_TOKEN }}` for authentication

This job runs independently of the build job, creating a release entry in the GitHub Releases section for the repository.

### Permissions

Both jobs require specific permissions:

**Build Job** ([.github/workflows/publish.yml:15-17]()):
- `packages: write` - To publish to GitHub Packages
- `contents: read` - To access repository code

**Release Job** ([.github/workflows/publish.yml:60-62]()):
- `packages: write` - For release operations
- `contents: read` - To access repository metadata

**Sources:** [.github/workflows/publish.yml:1-70]()

## Distribution Channels

The publish workflow distributes the library through two channels:

### NuGet Distribution

The primary distribution channel is NuGet.org. The `alirezanet/publish-nuget` action:
1. Builds the project in Release configuration
2. Packs the library into a `.nupkg` file
3. Pushes to NuGet.org using the API key
4. Sets the package version to match the Git tag

Users install the package via:
```
dotnet add package Eliot.UELib --version X.Y.Z
```

### GitHub Distribution

The secondary distribution channel is GitHub:

1. **Workflow Artifacts**: The build job uploads the `.nupkg` file as a workflow artifact named `Eliot.UELib`, accessible from the Actions tab

2. **GitHub Releases**: The release job creates a release entry with the version tag as the title, providing a downloadable reference point

This dual-channel approach ensures the package is accessible both through standard .NET package management tools and directly from the repository.

**Sources:** [.github/workflows/publish.yml:44-56](), [.github/workflows/publish.yml:64-69]()

## Version Management

The publish workflow uses Git tags as the single source of truth for versioning:

1. **Tag Format**: Enforces semantic versioning with regex pattern `^[0-9]+\.[0-9]+\.[0-9]+$`
2. **Version Extraction**: Uses `${{ github.ref_name }}` to extract the version from the tag
3. **Static Versioning**: Passes the extracted version to `VERSION_STATIC` parameter at [.github/workflows/publish.yml:49]()

This approach ensures:
- Version numbers are consistent across NuGet, GitHub Releases, and Git tags
- No manual version editing in project files is required
- Release process is fully automated by pushing a version tag

To create a new release, maintainers:
```bash
git tag 1.2.3
git push origin 1.2.3
```

The workflow automatically handles building, packaging, publishing to NuGet, and creating a GitHub Release.

**Sources:** [.github/workflows/publish.yml:6-7](), [.github/workflows/publish.yml:49]()

## Workflow Dependencies and Sequencing

```mermaid
graph TB
    subgraph "Development Phase"
        DevCommit["Developer Commit<br/>Feature/Fix"]
    end
    
    subgraph "Validation Phase"
        TestRun["Test Workflow<br/>Every Push/PR"]
        TestPass{Tests Pass?}
        BenchRun["Benchmark Workflow<br/>Master Branch Only"}
    end
    
    subgraph "Release Phase"
        TagCreate["Create Version Tag<br/>X.Y.Z"]
        BuildJobStart["Build Job<br/>Windows 2022"]
        ReleaseJobStart["Release Job<br/>Ubuntu"]
    end
    
    subgraph "Distribution Phase"
        NuGetPublish["Publish to NuGet.org"]
        GitHubArtifact["Upload GitHub Artifact"]
        GitHubRelease["Create GitHub Release"]
    end
    
    subgraph "Consumption Phase"
        NuGetUsers["NuGet Users<br/>dotnet add package"]
        GitHubUsers["GitHub Users<br/>Direct download"]
    end
    
    DevCommit --> TestRun
    TestRun --> TestPass
    TestPass -->|Pass| BenchRun
    TestPass -->|Fail| DevCommit
    
    BenchRun -->|Merged to Master| TagCreate
    
    TagCreate --> BuildJobStart
    TagCreate --> ReleaseJobStart
    
    BuildJobStart --> NuGetPublish
    BuildJobStart --> GitHubArtifact
    ReleaseJobStart --> GitHubRelease
    
    NuGetPublish --> NuGetUsers
    GitHubArtifact --> GitHubUsers
    GitHubRelease --> GitHubUsers
```

The workflows operate independently but follow a logical sequence:

1. **Continuous Testing**: Test workflow provides immediate feedback on all changes
2. **Performance Monitoring**: Benchmark workflow tracks master branch performance
3. **Independent Publishing**: Build and release jobs run in parallel when triggered
4. **Dual Distribution**: Both NuGet and GitHub channels are populated simultaneously

The workflows do not depend on each other's success, allowing:
- Failed tests on a feature branch do not block other development
- Benchmark failures do not prevent publishing
- Release creation proceeds regardless of build job status

**Sources:** [.github/workflows/test.yml:1-29](), [.github/workflows/benchmark.yml:1-34](), [.github/workflows/publish.yml:1-70]()

## GitHub Actions Configuration

All workflows use consistent tooling:

| Tool | Version | Purpose |
|------|---------|---------|
| `actions/checkout` | v6 | Repository checkout |
| `actions/setup-dotnet` | v5 | .NET SDK installation |
| `actions/upload-artifact` | v6 | Artifact storage (publish only) |
| .NET SDK | 8.0.x | Target framework |

The workflows pin action versions to major versions (e.g., `@v6`, `@v5`) to receive patch updates while maintaining compatibility. The .NET SDK uses the `8.0.x` pattern to automatically receive the latest patch version of .NET 8.

### Specialized Actions

Each workflow uses domain-specific actions:

**Benchmark Workflow**:
- `rhysd/github-action-benchmark@v1`: Performance tracking and alerting

**Publish Workflow**:
- `alirezanet/publish-nuget@v3.1.0`: NuGet package publishing
- `elgohr/Github-Release-Action@v5`: GitHub Release creation

These actions encapsulate complex operations (benchmark storage, NuGet pushing, release creation) into single steps with declarative configuration.

**Sources:** [.github/workflows/test.yml:14-19](), [.github/workflows/benchmark.yml:16-19](), [.github/workflows/publish.yml:21-24]()

---

# Page: Logging and Debugging

# Logging and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Test/InitializeTest.cs](Test/InitializeTest.cs)
- [Test/TestLogService.cs](Test/TestLogService.cs)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Services/LibServices.cs](src/Services/LibServices.cs)
- [src/Services/LogService.cs](src/Services/LogService.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This page documents UELib's logging and debugging infrastructure. The library uses a service-oriented logging system with support for custom log implementations, conditional debug logging, and specialized error tracking during deserialization.

For information about testing infrastructure, see [7.1](#7.1). For CI/CD workflows, see [7.3](#7.3).

---

## Overview

UELib provides a centralized logging system through the `ILogService` interface, accessed via the static `LibServices.LogService` singleton. The system supports:

- **Standard logging** for informational messages
- **Silent exception handling** for recoverable errors
- **Conditional debug logging** (DEBUG builds only)
- **Assertion support** with non-breaking behavior in release builds
- **Deserialization error tracking** with stream position context
- **Binary metadata recording** for detailed debugging (optional compile-time feature)

The logging architecture is designed to be swappable, allowing consumers to replace the default console-based logger with custom implementations for different environments (e.g., GUI applications, test frameworks).

---

## LogService Architecture

The logging system uses a simple interface-based design that allows dependency injection at application startup.

### Component Diagram

```mermaid
graph TB
    subgraph "Service Definition"
        ILogService["ILogService<br/>Interface"]
    end
    
    subgraph "Implementations"
        DefaultLogService["DefaultLogService<br/>Console output"]
        TestLogService["TestLogService<br/>Test framework integration"]
        CustomImpl["Custom Implementation<br/>User-defined"]
    end
    
    subgraph "Service Locator"
        LibServices["LibServices<br/>Static service container"]
    end
    
    subgraph "Consumers"
        UObject["UObject<br/>Deserialization logging"]
        UnrealStream["UPackageStream<br/>Stream operations"]
        UExportTableItem["UExportTableItem<br/>Export table logging"]
        OtherClasses["Other Classes<br/>General usage"]
    end
    
    ILogService --> DefaultLogService
    ILogService --> TestLogService
    ILogService --> CustomImpl
    
    LibServices --> ILogService
    
    UObject --> LibServices
    UnrealStream --> LibServices
    UExportTableItem --> LibServices
    OtherClasses --> LibServices
```

**Sources:** [src/Services/LogService.cs:5-11](), [src/Services/LibServices.cs:1-20](), [Test/TestLogService.cs:7-29]()

### ILogService Interface

The `ILogService` interface defines the contract for all logging implementations:

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `Log(string)` | `text` | Output a single string message |
| `Log(string, params object?[])` | `format`, `arg` | Output a formatted message |
| `SilentException(Exception)` | `exception` | Handle non-fatal exceptions without crashing |
| `SilentAssert(bool, string)` | `assert`, `message` | Assert a condition with message output |

**Sources:** [src/Services/LogService.cs:5-11]()

### Default Implementation

The `DefaultLogService` provides a simple console-based implementation:

- **Log methods**: Write to `Console.WriteLine`
- **SilentException**: Writes to `Console.Error`
- **SilentAssert**: In STRICT builds, uses `Contract.Assert`; otherwise outputs error message

This implementation is suitable for command-line tools and batch processing scenarios.

**Sources:** [src/Services/LogService.cs:13-41]()

### Test Implementation

The `TestLogService` adapts the logging system to MSTest:

- **Log methods**: No-op (commented out to reduce test noise)
- **SilentException**: Calls `Assert.Fail()` to fail the test immediately
- **SilentAssert**: Outputs to `Console.Error` (assertion check commented out)

This ensures that recoverable errors during testing are treated as test failures, making the test suite more strict.

**Sources:** [Test/TestLogService.cs:7-29](), [Test/InitializeTest.cs:6-14]()

---

## Debug Logging

UELib includes conditional debug logging that only executes in DEBUG builds, avoiding runtime overhead in release builds.

### Debug Methods

```mermaid
graph LR
    Caller["Caller Code"] --> DebugMethod["LibServices.Debug()"]
    DebugMethod --> ConditionalAttr["[Conditional(DEBUG)]<br/>Attribute"]
    
    ConditionalAttr -->|"DEBUG build"| LogService["LogService.Log()"]
    ConditionalAttr -->|"Release build"| NoOp["No-op<br/>Compiled out"]
```

**Sources:** [src/Services/LibServices.cs:9-19]()

The `LibServices` class provides two static debug methods:

| Method | Description |
|--------|-------------|
| `Debug(string)` | Output a simple debug message |
| `Debug(string, params object?[])` | Output a formatted debug message |

Both methods are marked with `[Conditional("DEBUG")]`, causing the compiler to remove all calls to these methods in non-DEBUG builds at compile time.

### Usage Patterns

Debug logging is used extensively during object loading to trace the deserialization pipeline:

- Loading object entry points: [src/Core/Classes/UObject.cs:170, 190, 236]()
- Parent structure loading: [src/Core/Classes/UObject.cs:198]()
- Stream position tracking during development

**Sources:** [src/Services/LibServices.cs:9-19](), [src/Core/Classes/UObject.cs:170, 190, 198, 236]()

---

## Error Handling Patterns

UELib distinguishes between different types of errors using specific logging patterns.

### Error Handling Flow

```mermaid
flowchart TD
    Start["Operation Start"] --> Operation["Execute Operation"]
    
    Operation --> Check{Error Type?}
    
    Check -->|"Fatal Error"| Throw["Throw Exception<br/>DeserializationException"]
    Check -->|"Recoverable Error"| Silent["LogService.SilentException()<br/>Continue execution"]
    Check -->|"Assertion Failure"| Assert["LogService.SilentAssert()<br/>Continue execution"]
    Check -->|"Success"| Success["Continue"]
    
    Throw --> Catch["Caught by Load()<br/>Store in UObject"]
    Catch --> SetState["Set ObjectState.Errorlized"]
    SetState --> RecordPos["Record ExceptionPosition"]
    RecordPos --> LogException["LogService.SilentException()"]
    LogException --> Return["Return to caller"]
    
    Silent --> Continue["Continue Processing"]
    Assert --> Continue
    Success --> Continue
    Continue --> End["Operation Complete"]
```

**Sources:** [src/Core/Classes/UObject.cs:214-234]()

### SilentException Usage

The `SilentException` method handles recoverable errors that should not crash the application:

**Use cases:**

1. **Unsupported game-specific features**: When encountering data structures not yet reverse-engineered
   - Example: [src/Core/Tables/UExportTableItem.cs:138, 153, 217, 227, 276, 291]()

2. **Conditional deserialization failures**: When attempting to interpret unknown object types
   - Example: [src/Core/Classes/UObject.cs:493-494]()

3. **Circular dependency detection**: When objects are already being deserialized
   - Example: [src/Core/Classes/UObject.cs:185]()

4. **Parent structure failures**: When super class cannot be deserialized
   - Example: [src/Core/Classes/UObject.cs:203]()

**Sources:** [src/Core/Classes/UObject.cs:185, 203, 493](), [src/Core/Tables/UExportTableItem.cs:138, 153, 217, 227, 276, 291]()

### SilentAssert Usage

The `SilentAssert` method validates assumptions without crashing in release builds:

**Primary use case:**

- **Stream position verification**: Ensuring complete deserialization
  - Example: [src/Core/Classes/UObject.cs:261]() - Verifies buffer was fully consumed

In STRICT builds (compile-time flag), `SilentAssert` uses `Contract.Assert` to enforce constraints. In normal builds, it outputs error messages but allows execution to continue.

**Sources:** [src/Core/Classes/UObject.cs:261](), [src/Services/LogService.cs:30-40]()

---

## Deserialization Error Tracking

UELib provides detailed error tracking for objects that fail during deserialization, enabling post-mortem analysis.

### Object Error State

```mermaid
graph TB
    subgraph "UObject Error Tracking"
        DeserializationState["DeserializationState<br/>(ObjectState flags)"]
        ThrownException["ThrownException<br/>(Exception object)"]
        ExceptionPosition["ExceptionPosition<br/>(Stream offset)"]
    end
    
    subgraph "ObjectState Flags"
        Deserialized["Deserialized<br/>0x01"]
        Errorlized["Errorlized<br/>0x02"]
        Deserializing["Deserializing<br/>0x04"]
    end
    
    DeserializationState --> Deserialized
    DeserializationState --> Errorlized
    DeserializationState --> Deserializing
    
    subgraph "Usage Flow"
        Load["UObject.Load()"] --> SetDeserializing["Set Deserializing flag"]
        SetDeserializing --> TryCatch["Try Deserialize()"]
        TryCatch -->|Success| SetDeserialized["Set Deserialized flag"]
        TryCatch -->|Exception| SetError["Set Errorlized flag"]
        SetError --> StoreException["Store ThrownException"]
        StoreException --> StorePosition["Store ExceptionPosition"]
        StorePosition --> LogError["LogService.SilentException()"]
    end
    
    Load --> DeserializationState
    StoreException --> ThrownException
    StorePosition --> ExceptionPosition
```

**Sources:** [src/Core/Classes/UObject.cs:108-121, 214-234]()

### Error Tracking Fields

| Field | Type | Purpose |
|-------|------|---------|
| `DeserializationState` | `ObjectState` | Bit flags indicating deserialization status |
| `ThrownException` | `Exception?` | The exception that caused deserialization failure |
| `ExceptionPosition` | `long` | Stream position where the exception occurred |

These fields enable:
- **Error reporting**: Applications can query which objects failed
- **Partial loading**: Package can be used even if some objects failed
- **Debugging**: Stream position pinpoints the exact byte that caused failure

**Sources:** [src/Core/Classes/UObject.cs:108-121]()

### ObjectState Enumeration

```
[Flags]
public enum ObjectState : byte
{
    Deserialized = 0x01,   // Object successfully loaded
    Errorlized = 0x02,     // Object failed during loading
    Deserializing = 0x04   // Object is currently being loaded
}
```

The `Deserializing` flag is used to detect circular dependencies where an object attempts to load itself during its own deserialization.

**Sources:** [src/Core/Classes/UObject.cs:108-117, 183-188]()

### Error Handling in Load()

The `UObject.Load()` method wraps deserialization with comprehensive error tracking:

1. **Pre-deserialization**: Set `Deserializing` flag to detect circular references
2. **Deserialize**: Call virtual `Deserialize()` method
3. **On success**: Set `Deserialized` flag, clear `Deserializing`
4. **On exception**: 
   - Set `Errorlized` flag
   - Store exception in `ThrownException`
   - Record stream position in `ExceptionPosition`
   - Log via `SilentException()`
   - Clear `Deserializing` flag

**Sources:** [src/Core/Classes/UObject.cs:214-234]()

---

## Binary Metadata Recording

When compiled with the `BINARYMETADATA` preprocessor directive, UELib can record detailed metadata about binary structure during deserialization.

### Recording System Architecture

```mermaid
graph TB
    subgraph "Conditional Compilation"
        BinaryMetadata["#if BINARYMETADATA"]
    end
    
    subgraph "Recording Infrastructure"
        IUnrealStream["IUnrealStream<br/>Record() method"]
        UObjectRecordStream["UObjectRecordStream<br/>Metadata tracking stream"]
        BinaryMetaData["BinaryMetaData<br/>Recorded structure"]
    end
    
    subgraph "Usage During Deserialization"
        UObject["UObject.Deserialize()"]
        Record["Record(varName, varObject)"]
        ConformRecord["ConformRecordPosition()"]
    end
    
    BinaryMetadata --> IUnrealStream
    BinaryMetadata --> UObjectRecordStream
    
    IUnrealStream --> Record
    IUnrealStream --> ConformRecord
    
    UObject --> Record
    UObject --> ConformRecord
    
    UObjectRecordStream --> BinaryMetaData
```

**Sources:** [src/UnrealStream.cs:64-65](), [src/Core/Classes/UObject.cs:208-212, 744-749]()

### Recording Methods

The `IUnrealStream` interface provides recording methods:

| Method | Purpose |
|--------|---------|
| `Record(string, object?)` | Record a named field and its value at current position |
| `ConformRecordPosition()` | Adjust recorded position after a seek/skip operation |

These methods are no-ops in normal builds but generate detailed structure information when `BINARYMETADATA` is defined.

**Sources:** [src/UnrealStream.cs:64-65, 732-740, 978-985]()

### UObject Recording Helper

The `UObject` class provides a conditional recording helper:

```csharp
[Conditional("BINARYMETADATA")]
[MethodImpl(MethodImplOptions.AggressiveInlining)]
internal void Record(string varName, object varObject = null)
{
    _Buffer.Record(varName, varObject);
}
```

This method is marked with `[Conditional("BINARYMETADATA")]`, causing it to be completely removed in non-BINARYMETADATA builds, avoiding any runtime overhead.

**Sources:** [src/Core/Classes/UObject.cs:744-749]()

### Usage Pattern

Throughout deserialization code, fields are recorded as they are read:

```
stream.Read(out NetIndex);
stream.Record(nameof(NetIndex), NetIndex);
```

This pattern appears extensively in:
- [src/Core/Classes/UObject.cs:388]() - NetIndex recording
- [src/Core/Classes/UObject.cs:404, 409, 460]() - Component template recording
- [src/Core/Classes/UObject.cs:521, 526]() - Flesh-specific data recording

The recorded metadata enables tools to visualize binary structure, validate deserialization correctness, and assist with reverse-engineering unknown formats.

**Sources:** [src/Core/Classes/UObject.cs:388, 404, 409, 460, 521, 526](), [src/UnrealStream.cs:64-65]()

---

## Custom Log Implementations

The logging system is designed for easy customization. Applications can replace the default logger by setting `LibServices.LogService` at startup.

### Implementation Guide

To create a custom log implementation:

1. **Implement the ILogService interface**:
   - Provide implementations for `Log`, `SilentException`, and `SilentAssert`
   - Consider your application's logging infrastructure (files, network, GUI, etc.)

2. **Register at application startup**:
   ```
   LibServices.LogService = new MyCustomLogService();
   ```

3. **Before loading any packages**: The service must be set before any UELib operations begin

### Example: Test Framework Integration

The test suite demonstrates custom log integration by replacing the default logger with one that integrates with MSTest:

```csharp
[AssemblyInitialize]
public static void AssemblyInit(TestContext context)
{
    LibServices.LogService = new TestLogService();
}
```

This ensures that `SilentException` calls during tests result in test failures via `Assert.Fail()`, making the test suite strict about error conditions.

**Sources:** [Test/InitializeTest.cs:6-14](), [Test/TestLogService.cs:7-29]()

### Example: GUI Application

A GUI application might implement:
- **Log methods**: Append to a text box or log viewer panel
- **SilentException**: Display error dialog with stack trace
- **SilentAssert**: Log assertion failures to a separate debug panel

The abstraction allows UELib to remain UI-agnostic while supporting rich diagnostic displays in consumer applications.

---

## Best Practices

### When to Use Each Logging Method

| Scenario | Method | Rationale |
|----------|--------|-----------|
| Development diagnostics | `LibServices.Debug()` | Zero overhead in release builds |
| User-visible progress | `LogService.Log()` | Informs user of operations |
| Unsupported game features | `LogService.SilentException()` | Continue processing other objects |
| Validation checks | `LogService.SilentAssert()` | Detect issues without crashing users |
| Unrecoverable errors | `throw DeserializationException` | Let caller decide how to handle |

### Error Handling Guidelines

1. **Use SilentException for partial failures**: When one object fails but others can succeed
2. **Throw exceptions for structural problems**: When the package itself is invalid
3. **Check DeserializationState before using objects**: Verify successful loading
4. **Preserve exception context**: `ThrownException` and `ExceptionPosition` aid debugging

### Recording Guidelines (BINARYMETADATA builds)

1. **Record immediately after read**: Ensures correct stream position
2. **Use nameof() for field names**: Prevents string typos and aids refactoring
3. **Call ConformRecordPosition() after skips**: Maintains position tracking accuracy
4. **Record complex structures**: Helps document nested data formats

---

## Summary

UELib's logging and debugging infrastructure provides:

- **Flexible logging**: Swappable ILogService implementations for different environments
- **Conditional debug output**: Zero-overhead debug logging in release builds
- **Error resilience**: SilentException pattern enables partial package loading
- **Rich error context**: Deserialization error tracking with stream positions
- **Binary structure debugging**: Optional metadata recording for reverse engineering

The system balances developer productivity (comprehensive debug output) with production performance (minimal overhead) through careful use of conditional compilation and abstraction.

**Sources:** [src/Services/LogService.cs:1-41](), [src/Services/LibServices.cs:1-20](), [src/Core/Classes/UObject.cs:108-234](), [src/UnrealStream.cs:64-65](), [Test/TestLogService.cs:1-29](), [Test/InitializeTest.cs:1-14]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This document provides comprehensive API documentation for the Unreal-Library (UELib) codebase. It serves as a technical reference for developers integrating UELib into their applications or extending the library to support additional Unreal Engine features.

**Scope:** This page covers the public API surface of UELib, including core classes, interfaces, enumerations, and their relationships. For detailed implementation guides on specific subsystems, see:
- Package loading and initialization: [Package Loading System](#2.1)
- Object hierarchy and relationships: [Object Model and Hierarchy](#2.2)
- Stream operations and I/O: [Stream System](#3.1)
- Decompilation interfaces: [Decompilation System](#4)

**Target Audience:** Developers who need to programmatically load, inspect, deserialize, or decompile Unreal Engine packages.

---

## API Organization

The UELib API is organized into the following major namespaces:

| Namespace | Purpose | Entry Points |
|-----------|---------|--------------|
| `UELib` | Root namespace containing package management | `UnrealPackage`, `UnrealLoader` |
| `UELib.Core` | Core object model (UObject hierarchy) | `UObject`, `UField`, `UStruct`, `UClass`, `UFunction`, `UProperty` |
| `UELib.Flags` | Flag enumerations and utilities | `ObjectFlag`, `PropertyFlag`, `FunctionFlag`, `ClassFlag` |
| `UELib.Branch` | Game-specific build detection and customization | `EngineBranch`, `PackageObjectLegacyVersion`, `GameBuild` |
| `UELib.Types` | Basic Unreal types | `UName`, `UGuid`, `UPackageIndex` |
| `UELib.Decoding` | Stream decoding/encryption | `IBufferDecoder` |

**Sources:** [src/UnrealPackage.cs:37-86](), [src/Core/Classes/UObject.cs:1-21]()

---

## Core Class Hierarchy

The following diagram illustrates the inheritance structure of core classes in the `UELib.Core` namespace:

```mermaid
graph TB
    UObject["UObject<br/>(Base class for all objects)"]
    UField["UField<br/>(Named member)"]
    UStruct["UStruct<br/>(Container with bytecode)"]
    UState["UState<br/>(Behavior state)"]
    UClass["UClass<br/>(Type definition)"]
    UFunction["UFunction<br/>(Callable method)"]
    UProperty["UProperty<br/>(Variable/parameter)"]
    UEnum["UEnum<br/>(Enumeration)"]
    UConst["UConst<br/>(Constant)"]
    UScriptStruct["UScriptStruct<br/>(Script struct)"]
    
    UObject --> UField
    UField --> UStruct
    UField --> UProperty
    UField --> UEnum
    UField --> UConst
    UStruct --> UState
    UStruct --> UFunction
    UStruct --> UScriptStruct
    UState --> UClass
    
    UProperty --> BoolProperty["UBoolProperty"]
    UProperty --> IntProperty["UIntProperty"]
    UProperty --> FloatProperty["UFloatProperty"]
    UProperty --> ObjectProperty["UObjectProperty"]
    UProperty --> ArrayProperty["UArrayProperty"]
    UProperty --> StructProperty["UStructProperty"]
```

**Sources:** [src/Core/Classes/UObject.cs:20-21](), [src/Core/Classes/UStruct.cs:16-17](), [src/Core/Classes/UClass.cs:12-13](), [src/Core/Classes/UFunction.cs:12-13](), [src/Core/Classes/UState.cs:17-18]()

---

## Package Management API

### UnrealPackage

`UnrealPackage` is the central coordinator for loading and managing Unreal packages. It represents a single `.upk`, `.u`, `.uasset`, or similar package file.

**Key Members:**

| Member | Type | Description |
|--------|------|-------------|
| `Stream` | `UPackageStream` | Binary stream for reading package data |
| `Summary` | `PackageFileSummary` | Package metadata (version, tables, GUID) |
| `Names` | `List<UNameTableItem>` | Name table entries |
| `Imports` | `List<UImportTableItem>` | Import table entries |
| `Exports` | `List<UExportTableItem>` | Export table entries |
| `Objects` | `List<UObject>` | Instantiated objects from exports |
| `Build` | `GameBuild` | Detected game build identity |
| `Branch` | `EngineBranch` | Game-specific behavior configuration |

**Location:** [src/UnrealPackage.cs:86-107]()

### UnrealLoader

Static utility class for loading packages.

```csharp
// Primary entry point
public static UnrealPackage LoadPackage(string packagePath, FileAccess mode = FileAccess.Read)
```

**Location:** [src/UnrealLoader.cs]() (referenced in README)

**Sources:** [src/UnrealPackage.cs:86-107](), [README.md:34-66]()

---

## Object Model API

### UObject

Base class for all serializable objects in the Unreal hierarchy. Represents the `Core.Object` class from UnrealScript.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `UName` | Object name |
| `ObjectFlags` | `UnrealFlags<ObjectFlag>` | Object behavior flags |
| `Class` | `UClass` | Object's class type (null for UClass itself) |
| `Outer` | `UObject` | Containing object (e.g., package or class) |
| `Package` | `UnrealPackage` | Owning package |
| `Table` | `UObjectTableItem` | Associated import/export table entry |
| `Properties` | `DefaultPropertiesCollection` | Deserialized default properties |

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `Load()` | `void` | Deserializes object data from package stream |
| `GetReferencePath()` | `string` | Full path like `"ClassName'Package.Outer.Object'"` |
| `GetPath()` | `string` | Dot-separated path like `"Package.Outer.Object"` |
| `EnumerateOuter()` | `IEnumerable<UObject>` | Iterator over outer chain |

**Location:** [src/Core/Classes/UObject.cs:20-147]()

**Sources:** [src/Core/Classes/UObject.cs:20-147]()

---

### UField

Base class for named members within structs/classes. Implements a linked list via `NextField`.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `NextField` | `UField` | Next sibling field in linked list |
| `Super` | `UStruct` | Parent struct (for UStruct derivatives) |

**Helper Methods:**

```csharp
IEnumerable<T> EnumerateFields<T>() where T : UField  // Iterate fields of specific type
```

**Location:** [src/Core/Classes/UField.cs]()

**Sources:** [src/Core/Classes/UObject.cs:20-147]()

---

### UStruct

Container for child fields and executable bytecode. Base class for `UFunction`, `UState`, `UClass`, and `UScriptStruct`.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Children` | `UField` | First child field (properties, functions, etc.) |
| `ScriptText` | `UTextBuffer` | Original UnrealScript source |
| `CppText` | `UTextBuffer` | Native C++ text |
| `StructFlags` | `UnrealFlags<StructFlag>` | Struct behavior flags |
| `ByteCodeManager` | `UByteCodeDecompiler` | Bytecode deserialization/decompilation |
| `ScriptOffset` | `long` | Offset to bytecode in package |
| `ScriptSize` | `int` | Size of bytecode in bytes |

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `EnumerateFields<T>()` | `IEnumerable<T>` | Iterate child fields of type T |

**Location:** [src/Core/Classes/UStruct.cs:16-72]()

**Sources:** [src/Core/Classes/UStruct.cs:16-72]()

---

### UClass

Represents a class definition, the fundamental type in UnrealScript.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `ClassFlags` | `UnrealFlags<ClassFlag>` | Class modifiers (e.g., `Abstract`, `Native`) |
| `Within` | `UClass` | Outer class constraint (for inner classes) |
| `ConfigName` | `UName` | Config file category name |
| `ClassGuid` | `UGuid` | Unique identifier (deprecated in UE3) |
| `ComponentDefaultObjectMap` | `UMap<UName, UObject>` | Default component instances |
| `ImplementedInterfaces` | `IList<int>` | Interface indices |

**Key Collections:**

| Collection | Type | Description |
|------------|------|-------------|
| `HideCategories` | `IList<int>` | Categories hidden in editor |
| `AutoExpandCategories` | `IList<int>` | Auto-expanded editor categories |
| `ClassGroups` | `IList<int>` | Class grouping for editor |

**Location:** [src/Core/Classes/UClass.cs:12-133]()

**Sources:** [src/Core/Classes/UClass.cs:12-133]()

---

### UFunction

Represents a callable function or operator.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `FunctionFlags` | `UnrealFlags<FunctionFlag>` | Function modifiers (e.g., `Native`, `Final`, `Exec`) |
| `NativeToken` | `ushort` | Native function index |
| `OperPrecedence` | `byte` | Operator precedence (if operator) |
| `RepOffset` | `ushort` | Replication offset |
| `FriendlyName` | `UName` | Human-readable name |
| `ReturnProperty` | `UProperty` | Return value property (if non-void) |

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `IsOperator()` | `bool` | True if function is an operator |
| `IsDelegate()` | `bool` | True if function is a delegate signature |
| `HasOptionalParamData()` | `bool` | True if has optional parameter defaults |

**Location:** [src/Core/Classes/UFunction.cs:12-43]()

**Sources:** [src/Core/Classes/UFunction.cs:12-43]()

---

### UProperty

Represents a variable, function parameter, or struct member.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Type` | `PropertyType` | Concrete property type enum |
| `PropertyFlags` | `UnrealFlags<PropertyFlag>` | Property modifiers |
| `ArrayDim` | `int` | Static array size (1 = not an array) |
| `CategoryName` | `UName` | Editor category |
| `ArrayEnum` | `UEnum` | Enum for array bounds |
| `RepOffset` | `ushort` | Replication offset |
| `RepNotifyFuncName` | `UName` | Function called on replication |

**Property Type Hierarchy:**

| Class | Represents | Example |
|-------|------------|---------|
| `UBoolProperty` | Boolean | `var bool bHidden;` |
| `UByteProperty` | Byte/Enum | `var byte Health;` |
| `UIntProperty` | Integer | `var int Count;` |
| `UFloatProperty` | Float | `var float Speed;` |
| `UStrProperty` | String | `var string PlayerName;` |
| `UNameProperty` | Name | `var name Tag;` |
| `UObjectProperty` | Object reference | `var Actor Target;` |
| `UClassProperty` | Class reference | `var class<Actor> SpawnClass;` |
| `UArrayProperty` | Dynamic array | `var array<int> Items;` |
| `UStructProperty` | Struct | `var Vector Location;` |
| `UDelegateProperty` | Delegate | `var delegate<OnClick> ClickHandler;` |

**Location:** [src/Core/Classes/Props/UProperty.cs:13-57]()

**Sources:** [src/Core/Classes/Props/UProperty.cs:13-57]()

---

## Stream System API

The stream system provides layered I/O for reading and writing Unreal packages.

```mermaid
graph TB
    IUnrealStream["IUnrealStream<br/>(Base stream interface)"]
    UnrealReader["UnrealReader<br/>(Binary deserialization)"]
    UnrealWriter["UnrealWriter<br/>(Binary serialization)"]
    
    UPackageStream["UPackageStream<br/>(Package-level stream)"]
    UObjectStream["UObjectStream<br/>(Object-level stream)"]
    UObjectRecordStream["UObjectRecordStream<br/>(Records metadata)"]
    
    IUnrealStream --> UnrealReader
    IUnrealStream --> UnrealWriter
    IUnrealStream --> UPackageStream
    UPackageStream --> UObjectStream
    UObjectStream --> UObjectRecordStream
```

**Sources:** [src/UnrealStream.cs:18-81]()

---

### IUnrealStream

Core streaming interface for reading/writing Unreal binary data.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Package` | `UnrealPackage` | Associated package |
| `Version` | `uint` | Package version |
| `LicenseeVersion` | `uint` | Licensee-specific version |
| `UE4Version` | `uint` | UE4-specific version |
| `Position` | `long` | Current stream position |
| `Length` | `long` | Total stream length |
| `Decoder` | `IBufferDecoder` | Optional encryption/decoding |

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `ReadObject<T>()` | `T` | Deserialize object reference |
| `ReadName()` | `UName` | Deserialize name reference |
| `Skip(int bytes)` | `void` | Advance position |
| `Seek(long offset, SeekOrigin)` | `long` | Set position |

**Location:** [src/UnrealStream.cs:28-81]()

**Sources:** [src/UnrealStream.cs:28-81]()

---

### UnrealReader

Binary reader with Unreal-specific deserialization methods.

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `ReadString()` | `string` | Length-prefixed string (ANSI or Unicode) |
| `ReadIndex()` | `int` | Compact index (1-5 bytes) or 32-bit |
| `ReadName()` | `UName` | Name table reference |
| `ReadCompactIndex()` | `int` | Variable-length signed integer |

**Location:** [src/UnrealStream.cs:256-519]()

**Sources:** [src/UnrealStream.cs:256-519]()

---

### UnrealWriter

Binary writer with Unreal-specific serialization methods.

**Key Methods:**

| Method | Returns | Description |
|--------|---------|-------------|
| `WriteString(string s)` | `void` | Write length-prefixed string |
| `WriteIndex(int index)` | `void` | Write compact or 32-bit index |
| `WriteName(UName value)` | `void` | Write name reference |
| `WriteCompactIndex(int index)` | `void` | Write variable-length integer |

**Location:** [src/UnrealStream.cs:83-251]()

**Sources:** [src/UnrealStream.cs:83-251]()

---

## Table Structures API

Package tables provide indirection and metadata for objects.

### UObjectTableItem

Abstract base for import/export table items.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `ObjectName` | `UName` | Object name |
| `OuterIndex` | `int` | Index to containing object |
| `Outer` | `UObjectTableItem` | Resolved outer reference |

**Location:** [src/Core/Tables/UObjectTableItem.cs]()

---

### UExportTableItem

Export table entry describing a package-defined object.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `ClassIndex` | `UPackageIndex` | Object's class |
| `SuperIndex` | `UPackageIndex` | Parent class (for UClass exports) |
| `ArchetypeIndex` | `UPackageIndex` | Template object (UE3) |
| `ObjectFlags` | `ulong` | Object flags |
| `SerialSize` | `int` | Object size in bytes |
| `SerialOffset` | `int` | Object offset in package |
| `ExportFlags` | `uint` | Export-specific flags (UE3) |
| `ComponentMap` | `UMap<UName, UPackageIndex>` | Component references (UE3) |
| `PackageGuid` | `UGuid` | Source package GUID (UE3) |

**Location:** [src/Core/Tables/UExportTableItem.cs:15-107]()

**Sources:** [src/Core/Tables/UExportTableItem.cs:15-107]()

---

### UImportTableItem

Import table entry describing an external reference.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `ClassPackage` | `UName` | Package containing the class |
| `ClassName` | `UName` | Class name |
| `PackageIndex` | `int` | Source package index |

**Location:** [src/Core/Tables/UImportTableItem.cs]()

---

### UNameTableItem

Name table entry containing a string.

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `string` | The string value |
| `Flags` | `ulong` | Name flags (case-insensitive, etc.) |

**Location:** [src/Core/Tables/UNameTableItem.cs]()

**Sources:** [src/Core/Tables/UExportTableItem.cs:15-107]()

---

## Type System API

### UName

Represents a name reference (index + number).

```csharp
public struct UName
{
    public int Index;      // Index into name table
    public int Number;     // Instance number for disambiguation (e.g., None_0, None_1)
}
```

**Implicit Conversion:** `UName` → `string` (resolves to name table entry)

**Location:** [src/Core/Types/UName.cs]()

---

### UPackageIndex

Represents an object reference (import or export).

```csharp
public struct UPackageIndex
{
    private int _index;
    
    // Positive = export index
    // Negative = import index
    // Zero = null reference
    
    public static implicit operator int(UPackageIndex index) => index._index;
    public static implicit operator bool(UPackageIndex index) => index._index != 0;
}
```

**Location:** [src/Core/Types/UPackageIndex.cs]()

**Sources:** [src/Core/Types/UName.cs](), [src/Core/Types/UPackageIndex.cs]()

---

## Flags System API

UELib uses a generic `UnrealFlags<TEnum>` wrapper for version-agnostic flag handling.

### UnrealFlags\<TEnum\>

```csharp
public struct UnrealFlags<TEnum> where TEnum : Enum
{
    private ulong _flags;
    
    public bool HasFlag(TEnum flag);
    public static implicit operator ulong(UnrealFlags<TEnum> flags);
}
```

**Key Flag Enums:**

| Enum | Applied To | Purpose |
|------|------------|---------|
| `ObjectFlag` | `UObject` | Object state (e.g., `Public`, `Transient`, `Native`) |
| `ClassFlag` | `UClass` | Class modifiers (e.g., `Abstract`, `Config`) |
| `FunctionFlag` | `UFunction` | Function behavior (e.g., `Final`, `Latent`, `Exec`) |
| `PropertyFlag` | `UProperty` | Property attributes (e.g., `Edit`, `Const`, `Net`) |
| `StructFlag` | `UStruct` | Struct characteristics (e.g., `Native`, `Immutable`) |
| `StateFlag` | `UState` | State behavior (e.g., `Editable`, `Auto`, `Simulated`) |

**Location:** [src/Flags/UnrealFlags.cs]()

**Sources:** [src/Flags/UnrealFlags.cs]()

---

## Build Detection API

### GameBuild

Encapsulates game identity detection.

```csharp
UnrealPackage.GameBuild.BuildName  // Enum with ~100 game identifiers
```

**Key Build Names:**

| Build | Engine | Version Range | Games |
|-------|--------|---------------|-------|
| `Unreal1` | UE1 | 61/000 | Unreal, Unreal Gold |
| `UT` | UE1 | 68-69/000 | Unreal Tournament, Deus Ex |
| `UT2004` | UE2.5 | 118-128/025-029 | UT2004, Killing Floor |
| `BioShock` | Vengeance | 130-143/056-059 | BioShock series |
| `Borderlands2` | GB | 832/046 | Borderlands 2 |
| `RocketLeague` | UE3 | 867-868/009-032 | Rocket League |
| `ME1` | SFX | 391/092, 491/1008, 684/171 | Mass Effect series |

**Location:** [src/UnrealPackage.cs:108-928]()

---

### PackageObjectLegacyVersion

Enum defining version milestones for serialization changes.

**Key Versions:**

| Constant | Version | Description |
|----------|---------|-------------|
| `LowestVersion` | 61 | Earliest supported UE1 version |
| `UE3` | 178 | First UE3 version |
| `CompactIndexDeprecated` | 178 | Compact indices replaced with 32-bit |
| `ObjectFlagsSizeExpandedTo64Bits` | 195 | Object flags expanded from 32 to 64 bits |
| `ArchetypeAddedToExports` | 220 | Archetype system introduced |
| `NumberAddedToName` | 343 | Name instance numbers added |

**Location:** [src/Branch/PackageObjectLegacyVersion.cs:5-361]()

**Sources:** [src/UnrealPackage.cs:108-928](), [src/Branch/PackageObjectLegacyVersion.cs:5-361]()

---

## EngineBranch API

Base class for game-specific customizations.

### EngineBranch

```csharp
public class EngineBranch
{
    // Override token map for custom bytecode
    public virtual void SetupTokenMap(UnrealPackage package);
    
    // Override property types
    public virtual void SetupPropertyTypes(UnrealPackage package);
    
    // Flag remapping
    public Dictionary<Type, EnumFlagMap> EnumFlagsMap;
}
```

**Specialized Branches:**

| Class | Games | Customizations |
|-------|-------|----------------|
| `DefaultEngineBranch` | Standard UE | Base implementation |
| `EngineBranchWillow` | Borderlands series | Custom tokens, properties |
| `EngineBranchRSS` | Batman: Arkham series | Custom tokens, flag remapping |
| `EngineBranchSCX` | Splinter Cell | Encrypted names |
| `EngineBranchSFX` | Mass Effect | Custom properties |

**Location:** [src/Branch/EngineBranch.cs]()

**Sources:** [src/Branch/EngineBranch.cs]()

---

## Quick Reference: Common API Patterns

### Loading a Package

```csharp
using UELib;

var package = UnrealLoader.LoadPackage(@"C:\Path\Package.upk");
package.InitializePackage();  // Deserialize all exports
```

**Sources:** [README.md:34-46]()

---

### Iterating Objects

```csharp
foreach (var obj in package.Objects)
{
    if ((int)obj > 0)  // Export
    {
        Console.WriteLine($"Export: {obj.Name} ({obj.Class?.Name})");
    }
}
```

**Sources:** [README.md:48-66]()

---

### Inspecting Class Structure

```csharp
var classObj = package.Objects.OfType<UClass>().FirstOrDefault();
if (classObj != null)
{
    foreach (var prop in classObj.EnumerateFields<UProperty>())
    {
        Console.WriteLine($"Property: {prop.Type} {prop.Name}");
    }
    
    foreach (var func in classObj.EnumerateFields<UFunction>())
    {
        Console.WriteLine($"Function: {func.FriendlyName}");
    }
}
```

---

### Reading Object Properties

```csharp
var obj = package.Objects[someIndex];
obj.Load();  // Ensure deserialized

if (obj.Properties != null)
{
    foreach (var prop in obj.Properties)
    {
        Console.WriteLine($"{prop.Name} = {prop.Value}");
    }
}
```

---

## Version Compatibility Table

| UE Generation | Package Version Range | API Support Level |
|---------------|----------------------|-------------------|
| UE1 | 61-69 | Full |
| UE2 | 100-159 | Full |
| UE2.5 | 118-178 | Full |
| UE3 | 178-868 | Full |
| UE4 (Early) | 868+ | Partial (limited UE4 support) |

**Sources:** [src/Branch/PackageObjectLegacyVersion.cs:5-361](), [README.md:83-278]()

---

## Interface Summary

### Serialization Interfaces

| Interface | Purpose | Key Methods |
|-----------|---------|-------------|
| `IUnrealSerializableClass` | Object serialization contract | `Serialize(IUnrealStream)`, `Deserialize(IUnrealStream)` |
| `IBinaryData` | Binary metadata tracking | `BinaryMetaData` property |
| `IUnrealArchive` | Archive context | `Version`, `LicenseeVersion`, `Package` |

---

### Decompilation Interfaces

| Interface | Purpose | Implementers |
|-----------|---------|--------------|
| `IUnrealDecompilable` | Decompilation contract | `UClass`, `UFunction`, `UState`, `UEnum` |
| `IUnrealNetObject` | Replication support | `UProperty`, `UFunction` |

**Sources:** [src/Core/Classes/UObject.cs:20-21]()

---

## Advanced Topics

### Custom Object Registration

Classes marked with `[UnrealRegisterClass]` are automatically instantiated for matching exports:

```csharp
[UnrealRegisterClass]
public class UTexture2D : UTexture
{
    // Custom deserialization logic
}
```

**Requirements:**
- Must inherit from `UObject`
- Class name must start with "U"
- Must be in the executing assembly (UELib)

**Location:** [src/UnrealPackage.cs:72-81]()

---

### Buffer Management

Objects automatically dispose their buffers after deserialization unless they contain script properties:

```csharp
protected virtual bool CanDisposeBuffer()
{
    return Properties.Count == 0;
}
```

**Location:** [src/Core/Classes/UObject.cs:345-348]()

**Sources:** [src/UnrealPackage.cs:72-81](), [src/Core/Classes/UObject.cs:345-348]()

---

# Page: Core Classes Reference

# Core Classes Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UProperty.cs](src/Core/Classes/Props/UProperty.cs)
- [src/Core/Classes/UClass.cs](src/Core/Classes/UClass.cs)
- [src/Core/Classes/UFunction.cs](src/Core/Classes/UFunction.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UState.cs](src/Core/Classes/UState.cs)
- [src/Core/Classes/UStruct.cs](src/Core/Classes/UStruct.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Eliot.UELib.csproj](src/Eliot.UELib.csproj)
- [src/UnrealBuild.cs](src/UnrealBuild.cs)
- [src/UnrealPackage.cs](src/UnrealPackage.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This page documents the core object model classes that represent Unreal Engine data structures. These classes form the foundation of UELib's deserialization and decompilation capabilities.

For information about the package loading process and build detection, see [Package Loading System](#2.1). For details on how bytecode is processed, see [Bytecode Deserialization](#3.4) and [Decompilation System](#4).

## Overview

The core classes implement a hierarchical object model that mirrors Unreal Engine's native type system. All objects inherit from `UObject`, with specialized subclasses representing different Unreal constructs like classes, functions, properties, and structs.

```mermaid
graph TB
    UObject["UObject<br/>Base class for all objects"]
    UField["UField<br/>Named member"]
    UStruct["UStruct<br/>Container with bytecode"]
    UState["UState<br/>Behavior state"]
    UClass["UClass<br/>Type definition"]
    UFunction["UFunction<br/>Callable method"]
    UProperty["UProperty<br/>Variable/parameter"]
    UEnum["UEnum<br/>Enumeration"]
    UConst["UConst<br/>Constant"]
    
    UObject --> UField
    UField --> UStruct
    UField --> UProperty
    UField --> UEnum
    UField --> UConst
    UStruct --> UState
    UStruct --> UFunction
    UState --> UClass
    
    style UObject fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UStruct fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UClass fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Core Class Hierarchy**

Sources: [src/Core/Classes/UObject.cs:21](), [src/Core/Classes/UField.cs](), [src/Core/Classes/UStruct.cs:17](), [src/Core/Classes/UState.cs:18](), [src/Core/Classes/UClass.cs:13](), [src/Core/Classes/UFunction.cs:13](), [src/Core/Classes/Props/UProperty.cs:13]()

## UnrealPackage

The `UnrealPackage` class is the top-level container representing a loaded `.upk`, `.u`, or `.uasset` file. It serves as the central coordinator for all package operations.

### Key Members

| Member | Type | Description |
|--------|------|-------------|
| `PackageName` | `string` | Filename without extension |
| `Summary` | `PackageFileSummary` | Header metadata (version, offsets, counts) |
| `Stream` | `UPackageStream` | Binary I/O stream |
| `Build` | `GameBuild` | Detected game/engine configuration |
| `Names` | `UNameTableItem[]` | String pool |
| `Imports` | `UImportTableItem[]` | External object references |
| `Exports` | `UExportTableItem[]` | Package-defined objects |
| `Objects` | `List<UObject>` | Initialized object instances |

Sources: [src/UnrealPackage.cs:86-103]()

### Table Structure

The package contains three core tables that enable object resolution:

```mermaid
graph LR
    Pkg["UnrealPackage"]
    Names["Names Table<br/>String pool"]
    Imports["Imports Table<br/>External references"]
    Exports["Exports Table<br/>Package objects"]
    Objects["Objects List<br/>Loaded instances"]
    
    Pkg --> Names
    Pkg --> Imports
    Pkg --> Exports
    Pkg --> Objects
    
    Exports -.references.-> Names
    Imports -.references.-> Names
    Exports -.references.-> Imports
    Exports -.references.-> Exports
    Objects -.constructed from.-> Exports
```

**Package Table Relationships**

Sources: [src/UnrealPackage.cs:86-103](), [src/Core/Tables/UObjectTableItem.cs](), [src/Core/Tables/UExportTableItem.cs](), [src/Core/Tables/UImportTableItem.cs]()

### Object Indexing

Objects are referenced using `UPackageIndex`, which can point to either imports (negative indices) or exports (positive indices):

- **Positive index**: References an entry in `Exports` (package-defined object)
- **Negative index**: References an entry in `Imports` (external object)
- **Zero**: Represents `None` (null reference)

Sources: [src/UnrealPackage.cs](), [src/Core/UPackageIndex.cs]()

## UnrealLoader

The `UnrealLoader` class provides the primary API for loading packages. It is a static utility class that handles file I/O and package initialization.

### Primary API

```
public static UnrealPackage LoadPackage(string packagePath, FileAccess fileAccess = FileAccess.Read)
```

This method:
1. Opens a `FileStream` for the package file
2. Deserializes the `PackageFileSummary` header
3. Auto-detects the `GameBuild` based on version numbers
4. Returns an initialized `UnrealPackage` instance

### Usage Pattern

```csharp
// Load package
var package = UnrealLoader.LoadPackage(@"C:\Path\Package.upk");

// Optional: Override platform if auto-detection fails
// package.CookerPlatform = BuildPlatform.Console;

// Initialize objects
package.InitializePackage();

// Access objects
foreach (var obj in package.Objects)
{
    // Process object
}
```

Sources: [README.md:34-66](), [src/UnrealLoader.cs]()

## UObject

`UObject` is the base class for all Unreal objects. It implements the fundamental serialization interface and provides common object metadata.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `UName` | Object name with optional number suffix |
| `ObjectFlags` | `UnrealFlags<ObjectFlag>` | Behavioral flags (e.g., Public, Transient) |
| `Class` | `UClass` | The object's type (null for imports and UClass itself) |
| `Outer` | `UObject` | Containing object (e.g., package or parent class) |
| `Package` | `UnrealPackage` | The package this object belongs to |
| `Table` | `UObjectTableItem` | Associated table item (export or import) |
| `Properties` | `DefaultPropertiesCollection` | Serialized property values |

Sources: [src/Core/Classes/UObject.cs:21-96]()

### Object States

Objects track their deserialization state using the `ObjectState` flags:

- `Deserialized`: Object has been fully loaded
- `Errorlized`: Deserialization encountered an error
- `Deserializing`: Deserialization is in progress

Sources: [src/Core/Classes/UObject.cs:109-119]()

### Deserialization

Objects are loaded on-demand via the `Load()` method, which:

1. Loads the object's super (parent) if it exists
2. Creates a `UObjectStream` from the export's serial data
3. Calls `Deserialize()` to read the object's structure
4. Reads tagged properties if applicable
5. Disposes the buffer if no properties require it

```mermaid
sequenceDiagram
    participant Client
    participant UObject
    participant UObjectStream
    participant Deserialize
    
    Client->>UObject: Load()
    UObject->>UObject: Load super first
    UObject->>UObjectStream: LoadStream()
    UObjectStream-->>UObject: buffer
    UObject->>Deserialize: Deserialize()
    Deserialize->>UObject: DeserializeProperties()
    UObject->>UObject: MaybeDisposeBuffer()
    UObject-->>Client: loaded
```

**Object Loading Sequence**

Sources: [src/Core/Classes/UObject.cs:154-237](), [src/Core/Classes/UObject.cs:424-575]()

### Object References

Objects can reference other objects through several mechanisms:

- **Class**: The object's type definition
- **Outer**: The containing object (forms a hierarchy)
- **Super**: The parent class (UStruct only)
- **Archetype**: The template object (UE3+)

These references use `UPackageIndex` and are resolved via `Package.IndexToObject()`.

Sources: [src/Core/Classes/UObject.cs:55-75]()

## UField

`UField` is the base class for named members within a struct or class. It implements a linked-list structure via the `NextField` property, allowing iteration through all fields in a container.

### Key Members

| Member | Type | Description |
|--------|------|-------------|
| `Super` | `UField` | Parent field (for inheritance) |
| `NextField` | `UField` | Next sibling in the field chain |

### Field Iteration

The `EnumerateFields<T>()` method provides type-safe iteration over fields:

```csharp
// Get all properties in a struct
var properties = myStruct.EnumerateFields<UProperty>();

// Get all functions in a class
var functions = myClass.EnumerateFields<UFunction>();
```

Sources: [src/Core/Classes/UField.cs]()

## UStruct

`UStruct` represents a container that can hold child fields (properties, functions, enums, constants) and executable bytecode. It is the base class for `UFunction`, `UState`, and `UClass`.

### Serialized Members

| Member | Type | Description |
|--------|------|-------------|
| `ScriptText` | `UTextBuffer` | Original UnrealScript source (editor only) |
| `CppText` | `UTextBuffer` | Native C++ text (editor only) |
| `StructFlags` | `UnrealFlags<StructFlag>` | Behavior flags (e.g., Native, Immutable) |
| `Children` | `UField` | First field in the linked list |
| `ScriptOffset` | `long` | Bytecode position in the export data |
| `ScriptSize` | `int` | Bytecode size in bytes |
| `ByteCodeManager` | `UByteCodeDecompiler` | Decompiled bytecode (loaded on-demand) |

Sources: [src/Core/Classes/UStruct.cs:17-72]()

### Bytecode Handling

If `ScriptSize > 0`, the struct contains executable bytecode. The bytecode is deserialized via `DeserializeScript()`:

1. Position the buffer at `ScriptOffset`
2. Create a `UByteCodeDecompiler` instance
3. Deserialize tokens until the script end

The bytecode can later be decompiled to UnrealScript via `UStruct.Decompile()`.

Sources: [src/Core/Classes/UStruct.cs:279-329]()

### Field Hierarchy

```mermaid
graph TB
    Struct["UStruct<br/>MyClass"]
    Child1["Children<br/>UConst"]
    Child2["NextField<br/>UEnum"]
    Child3["NextField<br/>UProperty"]
    Child4["NextField<br/>UFunction"]
    Child5["NextField<br/>UProperty"]
    
    Struct -->|Children| Child1
    Child1 -->|NextField| Child2
    Child2 -->|NextField| Child3
    Child3 -->|NextField| Child4
    Child4 -->|NextField| Child5
```

**Field Linked List Structure**

Sources: [src/Core/Classes/UStruct.cs:33](), [src/Core/Classes/UField.cs]()

## UClass

`UClass` extends `UState` and represents an Unreal type definition. It contains metadata about class behavior, configuration, and component instantiation.

### Serialized Members

| Member | Type | Description |
|--------|------|-------------|
| `ClassFlags` | `UnrealFlags<ClassFlag>` | Class modifiers (e.g., Abstract, Config) |
| `ClassGuid` | `UGuid` | Unique identifier (deprecated in UE3) |
| `Within` | `UClass` | Containment constraint |
| `ConfigName` | `UName` | INI file category for config variables |
| `ComponentDefaultObjectMap` | `UMap<UName, UObject>` | Component templates |
| `HideCategories` | `IList<int>` | Hidden editor categories |
| `ImplementedInterfaces` | `IList<int>` | Interface indices |

Sources: [src/Core/Classes/UClass.cs:14-132]()

### Class Flags

Common `ClassFlag` values include:

- `Abstract`: Cannot be instantiated
- `Config`: Has config variables
- `Transient`: Not saved to disk
- `Native`: Has native C++ code
- `PerObjectConfig`: Config per instance

Sources: [src/Flags/ClassFlags.cs]()

### Deserialization Flow

```mermaid
graph TD
    Start["UClass.Deserialize()"]
    Base["base.Deserialize()<br/>UState → UStruct → UField"]
    ClassFlags["Read ClassFlags"]
    Within["Read Within class"]
    ConfigName["Read ConfigName"]
    Categories["Read category lists<br/>HideCategories, etc"]
    Interfaces["Read ImplementedInterfaces"]
    Components["Read ComponentDefaultObjectMap"]
    
    Start --> Base
    Base --> ClassFlags
    ClassFlags --> Within
    Within --> ConfigName
    ConfigName --> Categories
    Categories --> Interfaces
    Interfaces --> Components
```

**UClass Deserialization Steps**

Sources: [src/Core/Classes/UClass.cs:145-669]()

### State and Function Maps

`UClass` inherits `FuncMap` from `UState`, which provides fast function lookup by name. This is used for virtual function dispatch and replication.

Sources: [src/Core/Classes/UState.cs:47](), [src/Core/Classes/UClass.cs]()

## UFunction

`UFunction` represents a callable method (function, operator, or delegate). It extends `UStruct` to contain parameters as child `UProperty` objects and bytecode for the function body.

### Serialized Members

| Member | Type | Description |
|--------|------|-------------|
| `NativeToken` | `ushort` | Native function index (0 for script functions) |
| `OperPrecedence` | `byte` | Operator precedence (for operators) |
| `FunctionFlags` | `UnrealFlags<FunctionFlag>` | Function modifiers |
| `RepOffset` | `ushort` | Replication offset (for replicated functions) |
| `FriendlyName` | `UName` | Display name (editor only) |

Sources: [src/Core/Classes/UFunction.cs:13-32]()

### Function Flags

Common `FunctionFlag` values include:

- `Final`: Cannot be overridden
- `Exec`: Console command
- `Native`: Implemented in C++
- `Event`: BluePrint event
- `Operator`: UnrealScript operator
- `PreOperator`: Prefix operator
- `Delegate`: Delegate function
- `NetReliable`: Reliably replicated

Sources: [src/Flags/FunctionFlags.cs]()

### Parameters and Return Values

Function parameters are stored as child `UProperty` objects with the `Parm` flag set. The return value is a property with the `ReturnParm` flag:

```csharp
// Get all parameters
var parameters = myFunction.EnumerateFields<UProperty>()
    .Where(prop => prop.PropertyFlags.HasFlag(PropertyFlag.Parm));

// Get return property
var returnProp = myFunction.EnumerateFields<UProperty>()
    .FirstOrDefault(prop => prop.PropertyFlags.HasFlag(PropertyFlag.ReturnParm));
```

Sources: [src/Core/Classes/UFunction.cs:36-41]()

### Replication

Functions marked with `FunctionFlag.Net` are replicated. The `RepOffset` and `RepReliable` properties determine replication behavior:

- `RepOffset`: Position in the replication data
- `RepReliable`: Whether the function is reliably replicated (derived from `NetReliable` flag)

Sources: [src/Core/Classes/UFunction.cs:27-30]()

## UProperty

`UProperty` represents a variable, parameter, or return value. It provides type information and serialization metadata for data fields.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Type` | `PropertyType` | Property type enum (Int, Float, Object, etc) |
| `ArrayDim` | `int` | Static array size (1 for non-arrays) |
| `PropertyFlags` | `UnrealFlags<PropertyFlag>` | Property modifiers |
| `CategoryName` | `UName` | Editor category |
| `RepOffset` | `ushort` | Replication offset (for replicated properties) |

Sources: [src/Core/Classes/Props/UProperty.cs:14-50]()

### Property Types

Properties are specialized by type through inheritance:

- `UByteProperty`: Byte or enum values
- `UIntProperty`: 32-bit integers
- `UBoolProperty`: Boolean values
- `UFloatProperty`: Floating-point numbers
- `UObjectProperty`: Object references
- `UNameProperty`: Name references
- `UStrProperty`: String values
- `UArrayProperty`: Dynamic arrays
- `UStructProperty`: Struct values
- `UDelegateProperty`: Delegate references

Sources: [src/Core/Classes/Props/]()

### Property Flags

Common `PropertyFlag` values include:

- `Edit`: Editable in editor
- `Const`: Read-only
- `Config`: Loaded from INI
- `Transient`: Not serialized
- `Parm`: Function parameter
- `OutParm`: Output parameter
- `ReturnParm`: Return value
- `Net`: Replicated

Sources: [src/Flags/PropertyFlags.cs]()

### Static Arrays

If `ArrayDim > 1`, the property represents a static array. The `ElementSize` field (upper 16 bits of `ArrayDim`) may contain element size information for certain builds.

Sources: [src/Core/Classes/Props/UProperty.cs:218-227]()

## Object Reference Resolution

The core classes use a sophisticated indexing system to reference objects across package boundaries.

```mermaid
graph TB
    subgraph "Reference Types"
        PackageIndex["UPackageIndex<br/>Signed 32-bit integer"]
        Positive["Positive Index<br/>Export reference"]
        Negative["Negative Index<br/>Import reference"]
        Zero["Zero<br/>None/null"]
    end
    
    subgraph "Resolution"
        IndexToObject["IndexToObject()<br/>Convert index to UObject"]
        ExportTable["Exports Table"]
        ImportTable["Imports Table"]
        ObjectInstance["UObject Instance"]
    end
    
    PackageIndex --> Positive
    PackageIndex --> Negative
    PackageIndex --> Zero
    
    Positive --> IndexToObject
    Negative --> IndexToObject
    IndexToObject --> ExportTable
    IndexToObject --> ImportTable
    ExportTable --> ObjectInstance
    ImportTable --> ObjectInstance
```

**Object Reference Resolution Flow**

### Resolution Algorithm

The `Package.IndexToObject(UPackageIndex index)` method resolves indices to object instances:

1. If `index == 0`, return `null`
2. If `index > 0`, lookup in `Exports[index-1]` and return the constructed object
3. If `index < 0`, lookup in `Imports[-index-1]` and return the import reference

Sources: [src/UnrealPackage.cs](), [src/Core/UPackageIndex.cs]()

## Serialization Context

All core classes deserialize through the `IUnrealStream` interface, which provides version-aware reading:

| Method | Description |
|--------|-------------|
| `ReadObject<T>()` | Read an object reference |
| `ReadName()` | Read a name reference |
| `ReadIndex()` | Read a compact or fixed-width index |
| `Read(out T)` | Read a primitive or struct value |

The stream tracks:
- `Version`: Package version (e.g., 867)
- `LicenseeVersion`: Game-specific version (e.g., 32)
- `UE4Version`: UE4-specific version
- `Package`: The owning UnrealPackage

This enables version-conditional deserialization throughout the class hierarchy.

Sources: [src/UnrealStream.cs:18-81](), [src/Core/Classes/UObject.cs:424-429]()

## Class Relationships Summary

```mermaid
graph TB
    subgraph "Package Level"
        UP["UnrealPackage"]
        Summary["PackageFileSummary"]
        Stream["UPackageStream"]
    end
    
    subgraph "Object Hierarchy"
        UO["UObject"]
        UF["UField"]
        US["UStruct"]
        USt["UState"]
        UC["UClass"]
        UFu["UFunction"]
        UP2["UProperty"]
    end
    
    subgraph "Supporting"
        Tables["Name/Import/Export Tables"]
        Props["DefaultPropertiesCollection"]
        ByteCode["UByteCodeDecompiler"]
    end
    
    UP --> Summary
    UP --> Stream
    UP --> Tables
    Tables --> UO
    
    UO --> UF
    UF --> US
    UF --> UP2
    US --> USt
    US --> UFu
    USt --> UC
    
    UO --> Props
    US --> ByteCode
```

**Complete Class Relationship Overview**

Sources: [src/UnrealPackage.cs](), [src/Core/Classes/UObject.cs](), [src/Core/Classes/UField.cs](), [src/Core/Classes/UStruct.cs](), [src/Core/Classes/UState.cs](), [src/Core/Classes/UClass.cs](), [src/Core/Classes/UFunction.cs](), [src/Core/Classes/Props/UProperty.cs]()

---

# Page: Stream and Serialization Reference

# Stream and Serialization Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Branch/PackageObjectLegacyVersion.cs](src/Branch/PackageObjectLegacyVersion.cs)
- [src/Core/Classes/Props/UDelegateProperty.cs](src/Core/Classes/Props/UDelegateProperty.cs)
- [src/Core/Classes/UObject.cs](src/Core/Classes/UObject.cs)
- [src/Core/Classes/UScriptStruct.cs](src/Core/Classes/UScriptStruct.cs)
- [src/Core/Classes/UStructDecompiler.cs](src/Core/Classes/UStructDecompiler.cs)
- [src/Core/Tables/UExportTableItem.cs](src/Core/Tables/UExportTableItem.cs)
- [src/Decompiler/IsCompilerAutoGeneratedHelper.cs](src/Decompiler/IsCompilerAutoGeneratedHelper.cs)
- [src/UnrealInterfaces.cs](src/UnrealInterfaces.cs)
- [src/UnrealMethods.cs](src/UnrealMethods.cs)
- [src/UnrealStream.cs](src/UnrealStream.cs)

</details>



This page documents the streaming and serialization infrastructure in UELib. It covers the stream classes that handle binary I/O operations, the reader/writer classes that provide Unreal-specific serialization methods, and the interfaces that define serialization contracts.

**Scope**: This page focuses on the low-level streaming and serialization API. For information about how objects use these streams during deserialization, see [Object Deserialization](#3.2). For package-level stream initialization, see [Package Loading System](#2.1).

---

## Stream Architecture Overview

The streaming system is organized into a layered hierarchy where high-level abstractions (`IUnrealStream`) delegate to lower-level implementations (`UPackageStream`, `UObjectStream`) that manage file and memory I/O.

```mermaid
graph TB
    subgraph "Interfaces"
        IUnrealArchive["IUnrealArchive<br/>Version & Package info"]
        IUnrealStream["IUnrealStream<br/>Stream operations"]
    end
    
    subgraph "Binary I/O"
        UnrealReader["UnrealReader<br/>Reads primitives & Unreal types"]
        UnrealWriter["UnrealWriter<br/>Writes primitives & Unreal types"]
        BinaryReader["BinaryReader"]
        BinaryWriter["BinaryWriter"]
    end
    
    subgraph "Stream Implementations"
        UPackageStream["UPackageStream<br/>File-backed stream<br/>Package-level I/O"]
        UObjectStream["UObjectStream<br/>Memory-backed stream<br/>Object-level I/O"]
        UObjectRecordStream["UObjectRecordStream<br/>Recording stream<br/>Binary metadata tracking"]
    end
    
    subgraph "Encoding Support"
        BigEndianEncodedStream["BigEndianEncodedStream<br/>Byte-order reversal"]
        MemoryDecoderStream["MemoryDecoderStream<br/>Decryption support"]
        IBufferDecoder["IBufferDecoder<br/>Decryption interface"]
    end
    
    subgraph "Serialization Contracts"
        IUnrealDeserializableClass["IUnrealDeserializableClass<br/>Deserialize(stream)"]
        IUnrealSerializableClass["IUnrealSerializableClass<br/>Serialize(stream) & Deserialize(stream)"]
    end
    
    IUnrealStream --|extends| IUnrealArchive
    UnrealReader --|extends| BinaryReader
    UnrealWriter --|extends| BinaryWriter
    
    UPackageStream .->|implements| IUnrealStream
    UObjectStream .->|implements| IUnrealStream
    UObjectRecordStream --|extends| UObjectStream
    
    IUnrealStream -->|uses| UnrealReader
    IUnrealStream -->|uses| UnrealWriter
    
    UPackageStream -->|wraps| BigEndianEncodedStream
    UObjectStream -->|wraps| BigEndianEncodedStream
    UObjectStream -->|wraps| MemoryDecoderStream
    
    MemoryDecoderStream -->|uses| IBufferDecoder
    
    IUnrealSerializableClass --|extends| IUnrealDeserializableClass
    
    UExportTableItem[UExportTableItem]
    UObject[UObject]
    
    UExportTableItem .->|implements| IUnrealSerializableClass
    UObject .->|uses| IUnrealStream
    
    style IUnrealStream fill:#e1f5ff,stroke:#333,stroke-width:2px
    style UPackageStream fill:#fff4e1,stroke:#333,stroke-width:2px
    style UObjectStream fill:#fff4e1,stroke:#333,stroke-width:2px
    style UnrealReader fill:#e8f5e9,stroke:#333,stroke-width:2px
    style UnrealWriter fill:#e8f5e9,stroke:#333,stroke-width:2px
```

**Sources**: [src/UnrealStream.cs:18-1106]()

---

## Core Stream Interfaces

### IUnrealArchive

Provides read-only access to package version information and build settings. All stream implementations expose these properties.

| Property | Type | Description |
|----------|------|-------------|
| `Package` | `UnrealPackage` | The package being processed |
| `Version` | `uint` | Package version number |
| `LicenseeVersion` | `uint` | Licensee-specific version |
| `UE4Version` | `uint` | UE4-specific version |
| `BigEndianCode` | `bool` | Whether data is big-endian encoded |

**Sources**: [src/UnrealStream.cs:18-26]()

### IUnrealStream

The primary stream interface that combines archive information with I/O operations. All serialization methods operate through this interface.

| Member | Return Type | Description |
|--------|-------------|-------------|
| `UR` | `UnrealReader` | Binary reader for this stream |
| `UW` | `UnrealWriter` | Binary writer for this stream |
| `Decoder` | `IBufferDecoder?` | Optional decoder for encrypted packages |
| `Serializer` | `IPackageSerializer` | Package-specific serializer |
| `Position` | `long` | Current stream position |
| `Length` | `long` | Total stream length |
| `AbsolutePosition` | `long` | Position relative to package start |
| `ReadObject<T>()` | `T?` | Reads an object reference by index |
| `WriteObject<T>(T)` | `void` | Writes an object reference by index |
| `ReadName()` | `UName` | Reads a name reference |
| `WriteName(UName)` | `void` | Writes a name reference |
| `Skip(int)` | `void` | Advances position by byte count |
| `Read(byte[], int, int)` | `int` | Reads bytes into buffer |
| `Seek(long, SeekOrigin)` | `long` | Seeks to position |
| `Record(string, object?)` | `IUnrealStream` | Records metadata for debugging |
| `ConformRecordPosition()` | `void` | Adjusts recorded position |

**Sources**: [src/UnrealStream.cs:28-81]()

---

## Stream Implementations

### UPackageStream

File-backed stream that provides package-level I/O. Wraps a `FileStream` and manages file access, big-endian encoding, and package signature validation.

```mermaid
graph LR
    FileOpen["File Open"] --> InitBuffer["InitBuffer()<br/>Create UnrealReader/Writer"]
    InitBuffer --> PostInit["PostInit(package)<br/>Validate signature"]
    PostInit --> CheckSignature{"Signature<br/>valid?"}
    CheckSignature -->|"0x9E2A83C1"| LittleEndian["Little-endian mode"]
    CheckSignature -->|"0xC1832A9E"| BigEndian["Big-endian mode<br/>Set BigEndianCode = true"]
    CheckSignature -->|"Other"| Error["Throw FileLoadException"]
    
    BigEndian --> WrapStream["Wrap stream with<br/>BigEndianEncodedStream"]
    WrapStream --> Ready["Stream Ready"]
    LittleEndian --> Ready
```

**Key Methods**:

| Method | Description |
|--------|-------------|
| `PostInit(UnrealPackage)` | Initializes stream after package creation; validates signature |
| `Read(byte[], int, int)` | Reads with optional decoding and byte-order reversal |
| `ReadObject<T>()` | Reads object index and resolves to `UObject` |
| `ReadName()` | Reads name index and resolves to `UName` |
| `EndianAgnosticRead(byte[], int, int)` | Reads without byte-order reversal |

**Properties**:

| Property | Type | Description |
|----------|------|-------------|
| `Package` | `UnrealPackage` | Associated package |
| `BigEndianCode` | `bool` | Whether stream data is big-endian |
| `IsChunked` | `bool` | Whether package has compressed chunks |
| `Decoder` | `IBufferDecoder?` | Decryption decoder instance |

**Sources**: [src/UnrealStream.cs:686-842]()

### UObjectStream

Memory-backed stream that provides object-level I/O. Created for each deserialized object by loading a slice of the package stream into memory.

**Constructors**:

```csharp
// Create from package stream and byte buffer
UObjectStream(IUnrealStream packageStream, byte[] buffer, long origin = 0)

// Create from package stream and base stream (e.g. MemoryDecoderStream)
UObjectStream(IUnrealStream packageStream, Stream baseStream, long origin = 0)
```

**Key Properties**:

| Property | Type | Description |
|----------|------|-------------|
| `BaseStream` | `Stream` | Underlying memory or decoder stream |
| `Position` | `long` | Position within object buffer |
| `AbsolutePosition` | `long` | Position relative to package start (`Position + _Origin`) |
| `Length` | `long` | Size of object buffer |

**Usage Pattern**:

Object streams are typically created by `UObject.LoadStream<T>()` which:
1. Reads object bytes from package into buffer
2. Optionally wraps buffer with `MemoryDecoderStream` if decoder is present
3. Wraps with `BigEndianEncodedStream` if package is big-endian
4. Instantiates `UObjectStream` (or subclass like `UObjectRecordStream`)

**Sources**: [src/UnrealStream.cs:885-1106](), [src/Core/Classes/UObject.cs:290-327]()

### BigEndianEncodedStream

Internal stream wrapper that reverses byte order on every read/write operation. Used to support big-endian encoded packages (e.g. console packages with signature `0xC1832A9E`).

```mermaid
graph LR
    ReadCall["Read(buffer, index, count)"] --> BaseRead["baseStream.Read()"]
    BaseRead --> Reverse["Array.Reverse(buffer)"]
    Reverse --> Return["Return byte count"]
    
    WriteCall["Write(buffer, offset, count)"] --> ReverseWrite["Array.Reverse(buffer)"]
    ReverseWrite --> BaseWrite["baseStream.Write()"]
```

**Note**: This implementation is marked as `FIXME: SLOW` in the source code due to the per-operation array reversal.

**Sources**: [src/UnrealStream.cs:614-649]()

### MemoryDecoderStream

Internal stream wrapper that decrypts bytes using an `IBufferDecoder` during read operations. Used for encrypted packages (e.g. "Huxley").

**Key Features**:
- Tracks absolute position in package for position-dependent decryption
- Decodes individual bytes via `DecodeByte(position, *byte)`
- Decodes buffer ranges via `DecodeRead(position, buffer, index, count)`

**Sources**: [src/UnrealStream.cs:850-883]()

---

## Binary I/O Classes

### UnrealReader

Extends `BinaryReader` with Unreal-specific deserialization methods. Handles version-dependent formats, compact indices, and string encodings.

#### Compact Index Format

Unreal uses a variable-length integer encoding (1-5 bytes) for older packages:

```mermaid
graph TD
    Start["Read byte 0"] --> CheckB0{"b0 & 0x40"}
    CheckB0 -->|"0"| Return1["Return 6-bit value<br/>(b0 & 0x3F)"]
    CheckB0 -->|"!= 0"| ReadB1["Read byte 1"]
    
    ReadB1 --> CheckB1{"b1 & 0x80"}
    CheckB1 -->|"0"| Return2["Return 13-bit value<br/>(b0 & 0x3F) | (b1 << 6)"]
    CheckB1 -->|"!= 0"| ReadB2["Read byte 2"]
    
    ReadB2 --> CheckB2{"b2 & 0x80"}
    CheckB2 -->|"0"| Return3["Return 20-bit value"]
    CheckB2 -->|"!= 0"| ReadB3["Read byte 3"]
    
    ReadB3 --> CheckB3{"b3 & 0x80"}
    CheckB3 -->|"0"| Return4["Return 27-bit value"]
    CheckB3 -->|"!= 0"| ReadB4["Read byte 4<br/>Return 32-bit value"]
    
    Return1 --> CheckSign{"b0 & 0x80"}
    Return2 --> CheckSign
    Return3 --> CheckSign
    Return4 --> CheckSign
    ReadB4 --> CheckSign
    
    CheckSign -->|"!= 0"| Negate["Negate result"]
    CheckSign -->|"0"| Done["Done"]
    Negate --> Done
```

#### Core Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `ReadString()` | `string` | Reads length-prefixed string (ANSI or Unicode) |
| `ReadString(int)` | `string` | Reads string with explicit length |
| `ReadAnsi()` | `string` | Reads null-terminated ANSI string |
| `ReadUnicode()` | `string` | Reads null-terminated Unicode string |
| `ReadIndex()` | `int` | Reads compact index or Int32 depending on version |
| `ReadCompactIndex()` | `int` | Reads 1-5 byte compact index format |
| `ReadName()` | `UName` | Reads name reference (index + number) |

#### String Format

Strings are serialized with a length prefix that indicates both length and encoding:
- **Positive length**: ANSI string (1 byte per character)
- **Negative length**: Unicode string (2 bytes per character)
- Length includes null terminator

```csharp
// Example from ReadString()
int unfixedSize = ReadIndex();
// Positive: ANSI, Negative: Unicode
return ReadString(unfixedSize);
```

#### Name Format

Names are serialized as:
1. Index into name table (compact index or Int32)
2. Optional number suffix (Int32, added in version 343)

Special builds (R6 Vegas, Shadow Strike) use packed formats.

**Sources**: [src/UnrealStream.cs:256-609]()

### UnrealWriter

Extends `BinaryWriter` with Unreal-specific serialization methods. Mirrors `UnrealReader` for writing data.

#### Core Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `WriteString(string)` | `s` | Writes length-prefixed string |
| `WriteAnsi(string)` | `s` | Writes null-terminated ANSI string |
| `WriteUnicode(string)` | `s` | Writes null-terminated Unicode string |
| `WriteIndex(int)` | `index` | Writes compact index or Int32 |
| `WriteCompactIndex(int)` | `index` | Writes 1-5 byte compact index |
| `WriteName(UName)` | `value` | Writes name reference |

#### Compact Index Encoding

```csharp
// Encodes integer to 1-5 bytes
bool isNegated = index < 0;
index = Math.Abs(index);
byte b0 = (byte)(index < 0x40 ? index : (index & 0x3F) | 0x40);
if (isNegated) b0 |= 0x80;
BaseStream.WriteByte(b0);
// ... continue encoding upper bits if needed
```

**Sources**: [src/UnrealStream.cs:83-251]()

---

## Serialization Interfaces

### IUnrealDeserializableClass

Base interface for classes that can be deserialized from a stream.

```csharp
public interface IUnrealDeserializableClass
{
    void Deserialize(IUnrealStream stream);
}
```

**Implementations**: Used by table items (`UExportTableItem`, `UImportTableItem`, `UNameTableItem`) and certain property types.

**Sources**: [src/UnrealInterfaces.cs:93-96]()

### IUnrealSerializableClass

Extends `IUnrealDeserializableClass` to support bidirectional serialization.

```csharp
public interface IUnrealSerializableClass : IUnrealDeserializableClass
{
    void Serialize(IUnrealStream stream);
}
```

**Primary Implementation**: `UExportTableItem` implements both `Serialize()` and `Deserialize()` to support reading and writing export table entries.

**Example Usage**:

```csharp
// From UExportTableItem.Serialize
public void Serialize(IUnrealStream stream)
{
    stream.Write(_ClassIndex);
    stream.Write(_SuperIndex);
    stream.Write((int)_OuterIndex);
    stream.Write(_ObjectName);
    // ... version-dependent logic
    stream.WriteIndex(SerialSize);
    stream.WriteIndex(SerialOffset);
    // ...
}
```

**Sources**: [src/UnrealInterfaces.cs:98-101](), [src/Core/Tables/UExportTableItem.cs:127-330]()

---

## Common Serialization Patterns

### Reading Objects

Objects are referenced by index in import/export tables. The stream provides helper methods to read indices and resolve them:

```csharp
// Extension method pattern
public static T? Read<T>(this IUnrealStream stream, out T? value) 
    where T : UObject
{
    value = stream.ReadObject<T>();
    return value;
}

// Usage in UDelegateProperty
Function = _Buffer.ReadObject<UFunction>();
```

**Sources**: [src/Core/Classes/Props/UDelegateProperty.cs:33-34]()

### Reading Names

Names are fundamental references used for object names, properties, etc.:

```csharp
// Read name reference
UName objectName = stream.ReadName();

// Access components
int index = objectName.Index;         // Index into name table
int number = objectName.Number;       // Suffix number (-1 if none)
string name = objectName.Name;        // Resolved string
```

**Sources**: [src/UnrealStream.cs:484-519]()

### Reading Structures

Atomic structures (e.g. `Vector`, `Color`, `Guid`) use marshal-based reading:

```csharp
// Extension method for atomic structs
stream.ReadStruct(out UGuid guid);
stream.ReadStruct(out PackageGuid);
```

**Sources**: [src/Core/Tables/UExportTableItem.cs:507]()

### Reading Arrays

Arrays are serialized as element count followed by elements:

```csharp
// Extension method pattern
stream.ReadArray(out GenerationNetObjectCount);

// Expands to:
int count = stream.ReadIndex();
array = new T[count];
for (int i = 0; i < count; i++)
{
    array[i] = stream.Read<T>();
}
```

**Sources**: [src/Core/Tables/UExportTableItem.cs:503]()

---

## Version-Dependent Serialization

### Version Checks

Serialization logic often depends on package version. The stream exposes version properties for conditional logic:

```csharp
if (stream.Version >= (uint)PackageObjectLegacyVersion.ArchetypeAddedToExports)
{
    _ArchetypeIndex = stream.ReadInt32();
}

if (stream.Version >= (uint)PackageObjectLegacyVersion.ObjectFlagsSizeExpandedTo64Bits)
{
    ObjectFlags = stream.ReadUInt64();
    // Swap high/low 32-bits for proper flag layout
    ObjectFlags = (ObjectFlags >> 32) | (ObjectFlags << 32);
}
else
{
    ObjectFlags = stream.ReadUInt32();
}
```

**Sources**: [src/Core/Tables/UExportTableItem.cs:352-397]()

### Build-Specific Logic

Some games require special handling identified by build name:

```csharp
#if BIOSHOCK
if (stream.Package.Build == UnrealPackage.GameBuild.BuildName.BioShock &&
    stream.Version >= 132)
{
    stream.Skip(sizeof(int));
}
#endif

#if BATMAN
if (stream.Package.Build == BuildGeneration.RSS)
{
    stream.Skip(sizeof(int));
}
#endif
```

**Sources**: [src/Core/Tables/UExportTableItem.cs:344-361]()

### Compact Index Deprecation

Older packages (< version 178) use compact indices; newer packages use plain `Int32`:

```csharp
public int ReadIndex()
{
    if (Archive.Version >= (uint)PackageObjectLegacyVersion.CompactIndexDeprecated)
    {
        return ReadInt32();
    }
    return ReadCompactIndex();
}
```

**Sources**: [src/UnrealStream.cs:462-477]()

---

## Advanced Features

### Buffer Decoding

Packages can be encrypted. The `IBufferDecoder` interface allows custom decryption:

```csharp
public interface IBufferDecoder
{
    void PreDecode(IUnrealStream stream);
    void DecodeRead(long position, byte[] buffer, int index, int count);
    unsafe void DecodeByte(long position, byte* ptr);
}
```

**Usage**: Set `stream.Decoder` before reading. The decoder is invoked automatically during read operations.

**Sources**: [src/UnrealStream.cs:658-666](), [src/UnrealStream.cs:850-883]()

### Binary Metadata Recording

`UObjectRecordStream` extends `UObjectStream` to track what data was read and where:

```csharp
stream.Record("PropertyName", propertyValue);
stream.ConformRecordPosition();

// Generates BinaryMetaData for debugging
BinaryMetaData metadata = stream.BinaryMetaData;
```

This is enabled with the `BINARYMETADATA` compilation symbol and used for debugging deserialization issues.

**Sources**: [src/Core/Classes/UObject.cs:208-213](), [src/Core/Classes/UObject.cs:746-749]()

### Position Tracking

Streams maintain both relative and absolute positions:

- **Position**: Relative to stream start (0-based within object buffer)
- **AbsolutePosition**: Relative to package start (includes object offset)

```csharp
// In UObjectStream
public long Position
{
    get => BaseStream.Position;
    set => BaseStream.Position = value;
}

public long AbsolutePosition
{
    get => Position + _Origin;
    set => Position = value - _Origin;
}
```

**Sources**: [src/UnrealStream.cs:946-965]()

---

## Stream Lifecycle Diagram

```mermaid
sequenceDiagram
    participant PL as "Package Loader"
    participant PS as "UPackageStream"
    participant UP as "UnrealPackage"
    participant UO as "UObject"
    participant OS as "UObjectStream"
    participant UR as "UnrealReader"
    
    PL->>PS: new UPackageStream(path)
    PS->>PS: InitBuffer()<br/>Create UnrealReader/Writer
    
    PL->>PS: PostInit(package)
    PS->>PS: Validate signature<br/>Set BigEndianCode
    PS->>UP: Package.Summary.Tag = signature
    
    UP->>UP: Read package tables<br/>(via PackageStream)
    
    UP->>UO: UObject.Load()
    UO->>PS: LoadStream<UObjectStream>()
    PS->>PS: Read object bytes<br/>from package
    PS->>OS: new UObjectStream(bytes, origin)
    OS->>OS: Wrap with BigEndianEncodedStream<br/>if BigEndianCode == true
    OS-->>UO: Return UObjectStream
    
    UO->>OS: Load(objectStream)
    OS->>UO: Deserialize(stream)
    UO->>OS: ReadObject(), ReadName(),<br/>ReadProperties()
    OS->>UR: Read(), ReadIndex(),<br/>ReadString(), etc.
    UR-->>OS: Data values
    OS-->>UO: Deserialized data
    
    UO->>OS: Close()
    OS->>OS: Dispose()
```

**Sources**: [src/UnrealStream.cs:686-842](), [src/Core/Classes/UObject.cs:154-344]()

---

# Page: Decompiler Reference

# Decompiler Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Branch/DefaultEngineBranch.cs](src/Branch/DefaultEngineBranch.cs)
- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Classes/Props/UPropertyDecompiler.cs](src/Core/Classes/Props/UPropertyDecompiler.cs)
- [src/Core/Classes/UClassDecompiler.cs](src/Core/Classes/UClassDecompiler.cs)
- [src/Core/Classes/UFunctionDecompiler.cs](src/Core/Classes/UFunctionDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealFlags.cs](src/UnrealFlags.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



This document describes the decompilation subsystem of UELib, which converts deserialized binary package data into human-readable UnrealScript source code. The decompiler operates on already-loaded objects and bytecode tokens to reconstruct class declarations, function definitions, and executable code statements.

For information about loading packages and deserializing binary data, see [Package Loading System](#2.1) and [Deserialization System](#3). For details on individual token types and their behavior, see [Token Reference](#8.4).

---

## Decompilation Architecture

The decompilation system operates on two parallel tracks: **object structure decompilation** and **bytecode decompilation**. Object decompilation reconstructs declarations (classes, functions, properties), while bytecode decompilation reconstructs executable code.

**High-Level Decompilation Flow**

```mermaid
graph TB
    subgraph "Entry Points"
        API["API Call<br/>object.Decompile()"]
        Export["Export to .uc<br/>SerializeExport()"]
    end
    
    subgraph "Object Decompilation"
        UClass["UClass.Decompile()<br/>ByteCodeDecompiler.cs:66-79"]
        UFunction["UFunction.Decompile()<br/>UFunctionDecompiler.cs:22-29"]
        UProperty["UProperty.Decompile()<br/>UPropertyDecompiler.cs:19-26"]
        UStruct["UStruct.Decompile()<br/>Base implementation"]
    end
    
    subgraph "Bytecode Decompilation"
        ByteCodeMgr["UByteCodeDecompiler<br/>ByteCodeDecompiler.cs:19-236"]
        InitDecompile["InitDecompile()<br/>ByteCodeDecompiler.cs:377-415"]
        DecompileLoop["Decompile Loop<br/>ByteCodeDecompiler.cs:459-753"]
        TokenDecompile["Token.Decompile()<br/>Individual tokens"]
    end
    
    subgraph "Support Systems"
        NestMgr["NestManager<br/>ByteCodeDecompiler.cs:243-351"]
        Formatting["Output Formatting<br/>FormatHeader, FormatFlags"]
        DecompState["UDecompilingState<br/>Indentation tracking"]
    end
    
    API --> UClass
    API --> UFunction
    API --> UProperty
    Export --> UClass
    
    UClass --> UStruct
    UClass --> UFunction
    UClass --> UProperty
    
    UFunction --> ByteCodeMgr
    UClass --> ByteCodeMgr
    
    ByteCodeMgr --> InitDecompile
    InitDecompile --> DecompileLoop
    DecompileLoop --> TokenDecompile
    DecompileLoop --> NestMgr
    
    TokenDecompile --> Formatting
    UClass --> Formatting
    UFunction --> Formatting
    UProperty --> Formatting
    
    Formatting --> DecompState
```

Sources: [src/ByteCodeDecompiler.cs:19-753](), [src/Core/Classes/UClassDecompiler.cs:1-620](), [src/Core/Classes/UFunctionDecompiler.cs:1-366](), [src/Core/Classes/Props/UPropertyDecompiler.cs:1-574]()

---

## IUnrealDecompilable Interface

All decompilable objects implement the `IUnrealDecompilable` interface, which defines a single method:

```csharp
public interface IUnrealDecompilable
{
    string Decompile();
}
```

This interface is implemented by:
- `UObject` and its derivatives (`UClass`, `UFunction`, `UProperty`, `UStruct`, `UState`, `UEnum`, `UConst`)
- `UByteCodeDecompiler` for bytecode decompilation
- Individual `Token` classes for expression decompilation
- `NestManager.Nest` for control flow structure decompilation

The `Decompile()` method returns a string representation of the object in UnrealScript syntax, with proper indentation managed by `UDecompilingState`.

Sources: [src/ByteCodeDecompiler.cs:19](), [src/Core/Tokens/Token.cs:13]()

---

## Object Decompilation

### UClass Decompilation

`UClass.Decompile()` orchestrates the generation of a complete class definition, calling specialized formatting methods in sequence:

| Method | Purpose | Output |
|--------|---------|--------|
| `FormatHeader()` | Class declaration with modifiers | `class MyClass extends Parent;` |
| `FormatCPPText()` | Native C++ text block | `cpptext { ... }` |
| `FormatConstants()` | Constant declarations | `const NAME = value;` |
| `FormatEnums()` | Enumeration definitions | `enum EType { ... }` |
| `FormatStructs()` | Struct definitions | `struct FData { ... }` |
| `FormatProperties()` | Variable declarations | `var int MyVar;` |
| `FormatReplication()` | Replication block | `replication { ... }` |
| `FormatFunctions()` | Function definitions | `function Name() { ... }` |
| `FormatStates()` | State definitions | `state Active { ... }` |
| `FormatDefaultProperties()` | Default property values | `defaultproperties { ... }` |

**Class Flag Formatting Process**

```mermaid
graph LR
    ClassFlags["ClassFlags<br/>Raw ulong value"]
    FlagMap["EngineBranch.ClassFlags<br/>Version-specific mapping"]
    HasFlag["HasClassFlag(ClassFlag)"]
    Output["String output<br/>'abstract', 'native', etc."]
    
    ClassFlags --> HasFlag
    FlagMap --> HasFlag
    HasFlag --> Output
```

The flag formatting logic in `FormatFlags()` [src/Core/Classes/UClassDecompiler.cs:180-457]() uses the version-normalized flag system to check for modifiers like `abstract`, `native`, `config`, `placeable`, etc. Flags are tested using `HasClassFlag()` which resolves to the correct bit position for the package version.

Sources: [src/Core/Classes/UClassDecompiler.cs:66-80](), [src/Core/Classes/UClassDecompiler.cs:100-457]()

### UFunction Decompilation

`UFunction.Decompile()` generates function signatures and body code:

**Function Decompilation Structure**

```mermaid
graph TB
    Header["FormatHeader()<br/>Signature generation"]
    Flags["FormatFlags()<br/>Modifiers: native, final, etc."]
    Parms["FormatParms()<br/>Parameter list with defaults"]
    Code["FormatCode()<br/>Body with locals and statements"]
    
    Locals["FormatLocals()<br/>Local variable declarations"]
    Script["DecompileScript()<br/>ByteCodeManager.Decompile()"]
    Meta["DecompileMeta()<br/>Metadata annotations"]
    
    Header --> Flags
    Header --> Parms
    Code --> Locals
    Code --> Script
    Header --> Meta
```

Key aspects:
- **Flag formatting** [src/Core/Classes/UFunctionDecompiler.cs:32-254](): Outputs modifiers like `private`, `protected`, `native(123)`, `reliable client`, `simulated`, `exec`, `event`, `delegate`, `operator(42)`, etc.
- **Parameter formatting** [src/Core/Classes/UFunctionDecompiler.cs:281-326](): Iterates function parameters, including optional parameter default values from bytecode tokens
- **Return type**: Determined by checking for `ReturnProperty` with `PropertyFlag.ReturnParm`

Optional parameters with defaults require bytecode parsing: the decompiler deserializes `DefaultParameterToken` tokens to extract default expressions [src/Core/Classes/UFunctionDecompiler.cs:306-314]().

Sources: [src/Core/Classes/UFunctionDecompiler.cs:22-362]()

### UProperty Decompilation

`UProperty.Decompile()` generates variable declarations with flags and metadata:

**Property Decompilation Components**

| Component | Method | Example Output |
|-----------|--------|----------------|
| Pre-declaration | `PreDecompile()` | `//@TOOLTIP` metadata |
| Flags | `FormatFlags()` | `const config private` |
| Type | `GetFriendlyType()` | `array<int>` |
| Name | Property name | `MyVariable` |
| Array size | `FormatSize()` | `[32]` or `[EMyEnum]` |
| Editor data | `DecompileEditorData()` | `(Category="Display")` |
| Metadata | `DecompileMeta()` | `<ToolTip=...>` |
| Post-declaration | `PostDecompile()` | Additional annotations |

The flag formatting logic [src/Core/Classes/Props/UPropertyDecompiler.cs:80-570]() handles numerous modifiers:

**Parameter-only flags** (when `Outer is UFunction`):
- `const`, `coerce`, `optional`, `out`, `skip`

**Variable-only flags**:
- `private`, `protected`, `privatewrite`, `protectedwrite`
- `native`, `config`, `globalconfig`, `localized`
- `transient`, `travel`, `input`
- `editconst`, `editfixedsize`, `editconstarray`
- `export`, `editinline`, `editinlineuse`, `editinlinenotify`
- `deprecated`, `noimport`, `noexport`, `serializetext`
- `repnotify(FunctionName)`, `interp`, `nontransactional`
- `duplicatetransient`, `editoronly`, `archetype`

Sources: [src/Core/Classes/Props/UPropertyDecompiler.cs:1-574]()

---

## Bytecode Decompilation

### UByteCodeDecompiler Core

The `UByteCodeDecompiler` class [src/ByteCodeDecompiler.cs:19-914]() is responsible for converting serialized bytecode into UnrealScript statements. It operates on a `UStruct` container (either `UFunction`, `UState`, or `UClass` for replication blocks).

**Key Members**

| Member | Type | Purpose |
|--------|------|---------|
| `DeserializedTokens` | `List<Token>` | All deserialized tokens in stream order |
| `CurrentTokenIndex` | `int` | Current position in token list during decompilation |
| `_Nester` | `NestManager` | Manages control flow nesting (if/else, loops, switch) |
| `_Labels` | `List<ULabelEntry>` | Jump targets for goto/jump statements |
| `_Buffer` | `UObjectStream` | Binary stream for token deserialization |
| `_Container` | `UStruct` | The owning structure containing bytecode |

**Decompilation Process Flow**

```mermaid
graph TB
    Deserialize["Deserialize()<br/>Token-by-token parsing"]
    InitDecompile["InitDecompile()<br/>Reset state, build label list"]
    DecompileLoop["Main Decompile Loop<br/>Process each token"]
    DecompileNests["DecompileNests()<br/>Insert braces"]
    Output["String Output<br/>UnrealScript code"]
    
    Deserialize --> InitDecompile
    InitDecompile --> DecompileLoop
    DecompileLoop --> DecompileNests
    DecompileNests --> Output
    
    subgraph "Per-Token Processing"
        CheckLabel["Check for label<br/>DecompileLabelForToken()"]
        CheckNests["Check for nest begin<br/>DecompileNests()"]
        CallDecompile["token.Decompile()"]
        AddSemicolon["Add semicolon if needed"]
    end
    
    DecompileLoop --> CheckLabel
    CheckLabel --> CheckNests
    CheckNests --> CallDecompile
    CallDecompile --> AddSemicolon
```

Sources: [src/ByteCodeDecompiler.cs:19-236](), [src/ByteCodeDecompiler.cs:377-753]()

### Initialization and State Management

`InitDecompile()` [src/ByteCodeDecompiler.cs:377-415]() resets decompilation state:
1. Clears nest chain (`_NestChain.Clear()`)
2. Creates new `NestManager`
3. Resets token index to -1
4. Resets indentation control flags
5. Builds temporary label list from `_Labels` (deduplicates jump targets with same position)

State management flags:
- `_IsWithinClassContext`: Indicates static call context (e.g., `Class.static.Function()`)
- `_CanAddSemicolon`: Marks statements that should end with `;`
- `_MustCommentStatement`: Forces statement to be commented out (e.g., redundant returns)
- `_PreIncrementTabs`, `_PostIncrementTabs`, `_PreDecrementTabs`, `_PostDecrementTabs`: Manage indentation changes

Sources: [src/ByteCodeDecompiler.cs:377-415]()

### Main Decompilation Loop

The main loop [src/ByteCodeDecompiler.cs:518-719]() processes tokens sequentially:

```mermaid
graph TB
    Start["while CurrentTokenIndex + 1 < DeserializedTokens.Count"]
    NextToken["NextToken (skip DebugInfoToken)"]
    CheckLabel["DecompileLabelForToken()"]
    TryDecompile["try { token.Decompile() }"]
    CatchError["catch { format error message }"]
    PreProcess["Handle _PreIncrementTabs, _PreDecrementTabs"]
    CheckComment["if _MustCommentStatement"]
    FormatOutput["Format output with tabs"]
    AddSemicolon["if _CanAddSemicolon, append ';'"]
    PostProcess["Handle _PostIncrementTabs, _PostDecrementTabs"]
    DecompileNests["DecompileNests()"]
    
    Start --> NextToken
    NextToken --> CheckLabel
    CheckLabel --> TryDecompile
    TryDecompile --> PreProcess
    TryDecompile --> CatchError
    CatchError --> FormatOutput
    PreProcess --> CheckComment
    CheckComment --> FormatOutput
    FormatOutput --> AddSemicolon
    AddSemicolon --> PostProcess
    PostProcess --> DecompileNests
    DecompileNests --> Start
```

Error handling: If token decompilation throws an exception, the decompiler catches it, outputs a commented error message, and attempts to list all tokens involved using `FormatAndDecompileTokens()` [src/ByteCodeDecompiler.cs:768-803]().

Sources: [src/ByteCodeDecompiler.cs:518-753]()

---

## Token System

### Token Base Class

All bytecode tokens inherit from `Token` [src/Core/Tokens/Token.cs:13-180](), which provides:

| Member | Type | Purpose |
|--------|------|---------|
| `Decompiler` | `UByteCodeDecompiler` | Back-reference to decompiler |
| `OpCode` | `byte` | Raw serialized byte-code |
| `Position` | `int` | Memory position relative to `ScriptOffset` |
| `Size` | `short` | Memory size inclusive of child tokens |
| `Deserialize(stream)` | method | Read token data from stream |
| `PostDeserialized()` | method | Post-processing after deserialization |
| `Decompile()` | method | Generate UnrealScript string |

**Token Helper Methods**

| Method | Purpose |
|--------|---------|
| `DecompileNext()` | Decompile next token, skipping `DebugInfoToken` |
| `NextToken()` | Get next token reference without decompiling |
| `AssertSkipCurrentToken<T>()` | Assert token type and advance index |
| `ReadName(stream)` | Read name reference with version handling |
| `ReadObject<T>(stream)` | Read object reference with alignment |

Sources: [src/Core/Tokens/Token.cs:1-212]()

### Token Categories

Tokens are organized into functional categories:

**Field Tokens** [src/Core/Tokens/FieldTokens.cs]()
- `InstanceVariableToken`: Class member variable
- `LocalVariableToken`: Function local variable
- `StateVariableToken`: State-local variable
- `DefaultVariableToken`: Default property access (`default.Property`)
- `OutVariableToken`: Out parameter reference
- `NativeParameterToken`: Native function parameter

**Function Tokens** [src/Core/Tokens/FunctionTokens.cs]()
- `FinalFunctionToken`: Final function call (non-virtual)
- `VirtualFunctionToken`: Virtual function call
- `GlobalFunctionToken`: Global function call
- `DelegateFunctionToken`: Delegate invocation
- `NativeFunctionToken`: Native function/operator call

**Jump Tokens** [src/Core/Tokens/JumpTokens.cs]()
- `JumpToken`: Unconditional jump (`goto`)
- `JumpIfNotToken`: Conditional jump (`if`)
- `ReturnToken`: Return statement
- `GotoLabelToken`: Named goto
- `SwitchToken`: Switch statement
- `CaseToken`: Case/default label
- `FilterEditorOnlyToken`: Editor-only code block

**Cast Tokens** [src/Core/Tokens/CastTokens.cs]()
- `PrimitiveCastToken`: Primitive type cast (e.g., `int()`, `string()`)
- `DynamicCastToken`: Dynamic class cast (`Class(expr)`)
- `MetaCastToken`: Metaclass cast (`Class<ClassType>(expr)`)
- `InterfaceCastToken`: Interface cast

**Context Tokens** [src/Core/Tokens/ContextTokens.cs]()
- `ContextToken`: Member access (`expr.member`)
- `ClassContextToken`: Static member access (`Class'X'.static.Func()`)
- `InterfaceContextToken`: Interface member access
- `StructMemberToken`: Struct member access

**Other Tokens** [src/Core/Tokens/OtherTokens.cs]()
- `NothingToken`: Empty value
- `AssertToken`: Assertion statement
- `DebugInfoToken`: Debug line information (hidden from output)
- `StructCmpEqToken`, `StructCmpNeToken`: Struct comparison
- `DelegateCmpEqToken`, `DelegateCmpNeToken`: Delegate comparison

Sources: [src/Core/Tokens/FieldTokens.cs:1-151](), [src/Core/Tokens/FunctionTokens.cs:1-353](), [src/Core/Tokens/JumpTokens.cs:1-860](), [src/Core/Tokens/CastTokens.cs:1-324](), [src/Core/Tokens/ContextTokens.cs:1-174](), [src/Core/Tokens/OtherTokens.cs:1-383]()

### Token Decompilation Patterns

**Operator Decompilation**

```mermaid
graph LR
    FunctionToken["FunctionToken<br/>or NativeFunctionToken"]
    CheckType["Check operator type"]
    PreOp["DecompilePreOperator()<br/>--expr, !expr"]
    BinOp["DecompileOperator()<br/>expr + expr"]
    PostOp["DecompilePostOperator()<br/>expr++"]
    FuncCall["DecompileCall()<br/>Func(args)"]
    
    FunctionToken --> CheckType
    CheckType --> PreOp
    CheckType --> BinOp
    CheckType --> PostOp
    CheckType --> FuncCall
```

Operators are identified by function flags (`FunctionFlag.Operator`, `FunctionFlag.PreOperator`) or native table metadata [src/Core/Tokens/FunctionTokens.cs:41-99]().

**Parameter Decompilation**

Function call tokens deserialize parameters until encountering `EndFunctionParmsToken`:

```csharp
while (!(DeserializeNext() is EndFunctionParmsToken)) ;
```

During decompilation, parameters are collected into a list and formatted with commas, handling empty arguments (`EmptyParmToken` outputs `,`) [src/Core/Tokens/FunctionTokens.cs:119-162]().

Sources: [src/Core/Tokens/FunctionTokens.cs:20-349]()

---

## NestManager and Control Flow

### NestManager Architecture

`NestManager` [src/ByteCodeDecompiler.cs:243-351]() reconstructs control flow structure by tracking scope boundaries. It maintains a list of `Nest` objects representing begin/end positions of control structures.

**Nest Types**

| Type | Description | Begin/End |
|------|-------------|-----------|
| `Scope` | Generic scope block | `{` / `}` |
| `If` | If statement | `if()` / `}` |
| `Else` | Else clause | `else` / `}` |
| `ForEach` | Foreach loop | `foreach()` / `}` |
| `Switch` | Switch statement | `switch()` / `}` |
| `Case` | Case label | `case:` / (no end) |
| `Default` | Default label | `default:` / (no end) |
| `Loop` | Generic loop | (condition) / `}` |

**Nest Structure**

```mermaid
classDiagram
    class NestManager {
        +UByteCodeDecompiler Decompiler
        +List~Nest~ Nests
        +AddNest(type, begin, end, creator)
        +AddNestBegin(type, position, creator)
        +AddNestEnd(type, position, creator)
        +TryAddNestEnd(type, position)
    }
    
    class Nest {
        +int Position
        +NestType Type
        +Token Creator
        +IsPastOffset(position)
        +Decompile()
    }
    
    class NestBegin {
        +Decompile() returns "{"
    }
    
    class NestEnd {
        +JumpToken HasElseNest
        +Decompile() returns "}"
    }
    
    NestManager --> Nest
    Nest <|-- NestBegin
    Nest <|-- NestEnd
```

Sources: [src/ByteCodeDecompiler.cs:243-351]()

### Nest Creation Process

Nests are created by jump tokens during deserialization. Key patterns:

**If Statement** [src/Core/Tokens/JumpTokens.cs:334-458]()
```
JumpIfNotToken creates:
- NestBegin at current position
- NestEnd at CodeOffset (jump target)
```

**If-Else Detection** [src/Core/Tokens/JumpTokens.cs:414-448]()
```
If a JumpToken appears immediately before JumpIfNotToken's target:
- Mark the JumpToken as potential else clause
- Link JumpToken to if's NestEnd via HasElseNest
- JumpToken.Decompile() checks link and either:
  - Returns empty string (else clause)
  - Returns explicit goto (not else)
```

**Switch Statement** [src/Core/Tokens/JumpTokens.cs:472-547]()
```
SwitchToken creates:
- NestBegin(Switch) at current position
- Multiple CaseToken creates:
  - NestBegin(Case) at case position
- Default case creates:
  - NestBegin(Default) at default position
Automatic NestEnd(Switch) added by break/return
```

**Loop Detection** [src/Core/Tokens/JumpTokens.cs:371-380]()
```
JumpIfNotToken checks if any later JumpToken jumps back to its position:
- If yes: IsLoop = true
- Creates NestType.Loop instead of NestType.If
```

Sources: [src/Core/Tokens/JumpTokens.cs:1-860]()

### Nest Decompilation

`DecompileNests()` [src/ByteCodeDecompiler.cs:824-906]() is called after each token to check if nest boundaries should be output:

**Nest Processing Algorithm**

```mermaid
graph TB
    Start["DecompileNests()"]
    LoopBegin["Loop through Nests"]
    CheckBegin{"Is NestBegin &&<br/>IsPastOffset?"}
    OutputBegin["Output Decompile()<br/>Increment tabs"]
    AddChain["Add to _NestChain"]
    RemoveBegin["Remove from Nests"]
    
    LoopEnd["Loop through Nests<br/>(reverse order)"]
    CheckEnd{"Is NestEnd &&<br/>IsPastOffset?"}
    CheckDefault{"Top of chain<br/>is Default?"}
    AutoBreak["Auto-insert 'break;'"]
    CheckSwitch{"Next is Switch?"}
    CloseSwitch["Auto-close Switch"]
    OutputEnd["Decrement tabs<br/>Output Decompile()"]
    CheckMatch{"Nest types<br/>match?"}
    Error["Output mismatch comment"]
    CheckElse{"HasElseNest<br/>!= null?"}
    OutputElse["Output 'else {'"]
    RemoveChain["Remove from _NestChain"]
    RemoveEnd["Remove from Nests"]
    
    Start --> LoopBegin
    LoopBegin --> CheckBegin
    CheckBegin -->|Yes| OutputBegin
    OutputBegin --> AddChain
    AddChain --> RemoveBegin
    RemoveBegin --> LoopBegin
    CheckBegin -->|No| LoopEnd
    
    LoopEnd --> CheckEnd
    CheckEnd -->|Yes| CheckDefault
    CheckDefault -->|Yes| AutoBreak
    AutoBreak --> CheckSwitch
    CheckSwitch -->|Yes| CloseSwitch
    CheckDefault -->|No| OutputEnd
    CloseSwitch --> OutputEnd
    OutputEnd --> CheckMatch
    CheckMatch -->|No| Error
    CheckMatch -->|Yes| CheckElse
    Error --> CheckElse
    CheckElse -->|Yes| OutputElse
    CheckElse -->|No| RemoveChain
    OutputElse --> RemoveChain
    RemoveChain --> RemoveEnd
    RemoveEnd --> LoopEnd
```

Special handling:
- **Default case auto-break**: When a non-Default nest closes while Default is on top of stack, auto-insert `break;` and close Default
- **Switch auto-close**: After closing Default, if next nest is Switch, auto-close it
- **Else insertion**: When closing an If nest with `HasElseNest` link, output `else {` and push new Else nest

Sources: [src/ByteCodeDecompiler.cs:824-906]()

### Jump Token Logic

`JumpToken.Decompile()` [src/Core/Tokens/JumpTokens.cs:154-281]() implements complex logic to determine statement type:

**Decision Tree**

```mermaid
graph TB
    Start["JumpToken.Decompile()"]
    CheckForward{"CodeOffset >= Position<br/>(forward jump)"}
    
    CheckSwitchBreak{"MarkedAsSwitchBreak ||<br/>JumpsOutOfSwitch() ||<br/>In Default nest?"}
    OutputBreak["return 'break'"]
    
    CheckForeachBreak{"In ForEach &&<br/>jumps to end?"}
    CheckIterNext{"Target is<br/>IteratorNextToken?"}
    OutputContinue["return 'continue'"]
    
    CheckLoop{"In Loop nest?"}
    CheckLoopBreak{"Jumps to loop end<br/>or end+10?"}
    
    CheckElse{"LinkedIfNest != null"}
    CheckOuterScope{"Would break<br/>outer scope?"}
    OutputGoto1["return 'goto label'"]
    OutputEmpty["return ''<br/>(else clause)"]
    
    CheckBackward{"CodeOffset < Position<br/>(backward jump)"}
    OutputGoto2["return 'goto label'"]
    
    Start --> CheckForward
    CheckForward -->|Yes| CheckSwitchBreak
    CheckSwitchBreak -->|Yes| OutputBreak
    CheckSwitchBreak -->|No| CheckForeachBreak
    CheckForeachBreak -->|Yes| CheckIterNext
    CheckIterNext -->|Yes| OutputContinue
    CheckIterNext -->|No| OutputBreak
    CheckForeachBreak -->|No| CheckLoop
    CheckLoop -->|Yes| CheckLoopBreak
    CheckLoopBreak -->|Yes| OutputGoto1
    CheckLoop -->|No| CheckElse
    CheckElse -->|Yes| CheckOuterScope
    CheckOuterScope -->|Yes| OutputGoto1
    CheckOuterScope -->|No| OutputEmpty
    CheckElse -->|No| CheckBackward
    
    CheckForward -->|No| CheckBackward
    CheckBackward -->|Yes| OutputGoto2
```

Helper method `JumpsOutOfSwitch()` [src/Core/Tokens/JumpTokens.cs:283-313]() scans forward from current token to jump target, looking for `CaseToken` with `IsDefault=true` (default label). If found after the jump target, the jump escapes the switch.

Sources: [src/Core/Tokens/JumpTokens.cs:82-332]()

---

## Formatting and Output Generation

### Indentation Management

`UDecompilingState` (not shown in provided files, but referenced throughout) manages indentation:

| Method | Purpose |
|--------|---------|
| `Tabs` | Current indentation string |
| `AddTab()` | Increase indentation by 1 level |
| `RemoveTab()` | Decrease indentation by 1 level |
| `AddTabs(n)` | Increase indentation by n levels |
| `RemoveTabs(n)` | Decrease indentation by n levels |

The decompiler controls indentation timing:
- `_PreIncrementTabs`, `_PostIncrementTabs`: Increment before/after current statement
- `_PreDecrementTabs`, `_PostDecrementTabs`: Decrement before/after current statement

Sources: [src/ByteCodeDecompiler.cs:441-444](), [src/ByteCodeDecompiler.cs:594-698]()

### Flag Formatting

Flags are formatted using `UnrealFlags<TEnum>` structure [src/UnrealFlags.cs:9-215]():

**Flag Resolution Process**

```mermaid
graph LR
    RawFlags["Raw ulong value<br/>(from binary)"]
    FlagsMap["ulong[] FlagsMap<br/>(version-specific)"]
    EnumIndex["TEnum flag index"]
    
    HasFlag["HasFlag(TEnum)<br/>Check if set"]
    GetFlag["GetFlag(TEnum)<br/>Get raw bits"]
    
    RawFlags --> HasFlag
    FlagsMap --> HasFlag
    EnumIndex --> HasFlag
    
    FlagsMap --> GetFlag
    EnumIndex --> GetFlag
```

Example from `UProperty.FormatFlags()`:
```csharp
if (HasPropertyFlag(PropertyFlag.Const))
{
    output += "const ";
    copyFlags &= ~PropertyFlags.GetFlag(PropertyFlag.Const);
}
```

The normalized enum (e.g., `PropertyFlag.Const`) is resolved through the `EngineBranch.PropertyFlags` map to the actual bit position for the current package version [src/Branch/DefaultEngineBranch.cs:243-363]().

Sources: [src/UnrealFlags.cs:1-215](), [src/Core/Classes/Props/UPropertyDecompiler.cs:80-570](), [src/Branch/DefaultEngineBranch.cs:243-363]()

### Comment Generation

The decompiler supports several comment mechanisms:

| Mechanism | Usage | Example |
|-----------|-------|---------|
| `PreComment` | Comment before statement | `// End:0x42` |
| `PostComment` | Comment after statement | `/* Something */` |
| `_MustCommentStatement` | Force entire statement to be commented | `//return;` |
| Native declaration | Function header comment | `// Export UClass::execFunc(...)` |

Comments are populated by tokens during decompilation and output by the main loop [src/ByteCodeDecompiler.cs:609-625]().

Sources: [src/ByteCodeDecompiler.cs:446-447](), [src/ByteCodeDecompiler.cs:609-625]()

### Label Management

Labels are tracked in two structures:
- `_Labels`: Persistent list populated during `PostDeserialized()` by jump tokens
- `_TempLabels`: Temporary list built during `InitDecompile()` with reference counts

**Label Format**: `J0x{offset:X3}` for compiler-generated labels, or custom names for state labels

Labels are decompiled by `DecompileLabelForToken()` [src/ByteCodeDecompiler.cs:805-822]() when the current token position matches a label position. The label is removed from `_TempLabels` after output to prevent duplicates.

Jump tokens can suppress label output by calling `NoJumpLabel()` when the jump is translated to `break`, `continue`, or part of control flow structure.

Sources: [src/ByteCodeDecompiler.cs:398-414](), [src/ByteCodeDecompiler.cs:805-822](), [src/Core/Tokens/JumpTokens.cs:315-331]()

---

## Configuration and Customization

### UnrealConfig

`UnrealConfig` (referenced but not in provided files) controls output formatting:
- `PrintBeginBracket()`: Returns `\r\n{` or customized bracket style
- `PrintEndBracket()`: Returns `\r\n}` or customized bracket style
- `Indention`: Tab character or spaces
- `SuppressComments`: Whether to output comments

Used throughout decompilers to ensure consistent formatting.

Sources: [src/ByteCodeDecompiler.cs:606-607](), [src/Core/Classes/UClassDecompiler.cs:514]()

### Debug Modes

Preprocessor directives control debug output:
- `DEBUG_HIDDENTOKENS`: Show normally hidden tokens (e.g., `DebugInfoToken`)
- `DEBUG_TOKENPOSITIONS`: Output token position information
- `DEBUG_NESTS`: Show nest begin/end markers in output

These are useful for troubleshooting decompilation issues.

Sources: [src/ByteCodeDecompiler.cs:291-297](), [src/ByteCodeDecompiler.cs:468-470](), [src/ByteCodeDecompiler.cs:629-658]()

---

## Error Handling

The decompiler employs defensive error handling at multiple levels:

**Token-Level Errors** [src/ByteCodeDecompiler.cs:568-587]()
- Catch exceptions during `Token.Decompile()`
- Output commented error message with exception type
- Attempt to list involved tokens using `FormatAndDecompileTokens()`

**Nest-Level Errors** [src/ByteCodeDecompiler.cs:700-718]()
- Catch exceptions during `DecompileNests()`
- Output failure comment with nest count and last nest info

**Top-Level Errors** [src/ByteCodeDecompiler.cs:736-746]()
- Catch catastrophic exceptions
- Output "Cannot recover" message
- Restore original indentation

All errors are logged via `LibServices.LogService.SilentException()` for debugging without crashing.

Sources: [src/ByteCodeDecompiler.cs:568-746]()

---

# Page: Token Reference

# Token Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ByteCodeDecompiler.cs](src/ByteCodeDecompiler.cs)
- [src/Core/Tokens/CastTokens.cs](src/Core/Tokens/CastTokens.cs)
- [src/Core/Tokens/ContextTokens.cs](src/Core/Tokens/ContextTokens.cs)
- [src/Core/Tokens/FieldTokens.cs](src/Core/Tokens/FieldTokens.cs)
- [src/Core/Tokens/FunctionTokens.cs](src/Core/Tokens/FunctionTokens.cs)
- [src/Core/Tokens/JumpTokens.cs](src/Core/Tokens/JumpTokens.cs)
- [src/Core/Tokens/OtherTokens.cs](src/Core/Tokens/OtherTokens.cs)
- [src/Core/Tokens/Token.cs](src/Core/Tokens/Token.cs)
- [src/UnrealTokens.cs](src/UnrealTokens.cs)

</details>



This page provides a comprehensive reference for all bytecode token types in UELib's decompilation system. Tokens are the fundamental units of bytecode representation, where each token corresponds to an UnrealScript expression or statement construct that has been serialized into the binary package format.

For information about how tokens are processed and organized into control flow structures, see [Nest Manager and Control Flow](#4.5). For details on the overall bytecode decompilation architecture, see [Bytecode Token System](#4.4).

---

## Token Architecture

Tokens are instances of classes derived from the abstract `Token` base class defined in [src/Core/Tokens/Token.cs:13-180](). Each token type is annotated with an `[ExprToken]` attribute that maps it to a specific bytecode opcode value from the `ExprToken` enum in [src/UnrealTokens.cs:6-480]().

```mermaid
graph TB
    subgraph "Bytecode Stream"
        OpCode["Byte OpCode<br/>(0x00-0xFF)"]
        Data["Serialized Data<br/>(Type-specific)"]
    end
    
    subgraph "Token Factory"
        Factory["TokenFactory.CreateToken<br/>Maps OpCode → Token Type"]
        Registry["Token Type Registry<br/>ExprToken → Type"]
    end
    
    subgraph "Token Instance"
        TokenObj["Token Instance"]
        Deserialize["Deserialize()<br/>Read type-specific data"]
        PostDeserialize["PostDeserialized()<br/>Setup labels/nests"]
        Decompile["Decompile()<br/>Generate UnrealScript text"]
    end
    
    subgraph "Decompiler State"
        DecompilerRef["UByteCodeDecompiler"]
        Position["Position<br/>StoragePosition"]
        Size["Size<br/>StorageSize"]
    end
    
    OpCode --> Factory
    Registry --> Factory
    Factory --> TokenObj
    Data --> Deserialize
    TokenObj --> Deserialize
    Deserialize --> PostDeserialize
    PostDeserialize --> Decompile
    
    TokenObj --> DecompilerRef
    TokenObj --> Position
    TokenObj --> Size
    
    style Factory fill:#99ccff
    style TokenObj fill:#99ff99
    style Decompile fill:#ffcc99
```

**Sources:** [src/Core/Tokens/Token.cs:13-180](), [src/ByteCodeDecompiler.cs:201-236](), [src/UnrealTokens.cs:6-480]()

### Token Lifecycle

Each token passes through four phases during processing:

1. **Factory Creation** - `TokenFactory.CreateToken<Token>(opCode)` instantiates the appropriate token type based on the opcode
2. **Deserialization** - `Deserialize(stream)` reads type-specific data from the bytecode stream and recursively deserializes child tokens
3. **Post-Deserialization** - `PostDeserialized()` performs setup such as registering labels or configuring nests
4. **Decompilation** - `Decompile()` generates the UnrealScript source text by recursively decompiling child tokens

**Sources:** [src/ByteCodeDecompiler.cs:220-236]()

---

## Base Token Class

All tokens inherit from the abstract `Token` class defined in [src/Core/Tokens/Token.cs:13-180]().

| Property | Type | Description |
|----------|------|-------------|
| `Decompiler` | `UByteCodeDecompiler` | Reference to the parent decompiler instance |
| `Package` | `UnrealPackage` | The package being decompiled (via `Decompiler._Package`) |
| `OpCode` | `byte` | Raw serialized byte-code value (e.g., 0x36 for StructMember in UE2) |
| `Position` | `int` | Memory offset relative to `UStruct.ScriptOffset` |
| `StoragePosition` | `int` | Stream offset where this token begins |
| `Size` | `short` | Total size in memory including child tokens |
| `StorageSize` | `short` | Total size in stream including child tokens |

### Protected Helper Methods

| Method | Purpose |
|--------|---------|
| `DecompileNext()` | Decompile the next token, automatically skipping `DebugInfoToken` |
| `NextToken()` / `NextToken<T>()` | Get the next token reference, skipping debug tokens |
| `DeserializeNext()` / `DeserializeNext<T>()` | Deserialize the next token in the stream |
| `ReadName(stream)` | Read a name reference with automatic memory alignment |
| `ReadObject<T>(stream)` | Read an object reference with automatic memory alignment |

**Sources:** [src/Core/Tokens/Token.cs:13-180]()

---

## Token Categories Overview

Tokens are organized into functional categories based on the UnrealScript construct they represent:

```mermaid
graph TB
    Token["Token<br/>(Abstract Base)"]
    
    Field["Field Tokens<br/>Variable References"]
    Function["Function Tokens<br/>Function Calls"]
    Jump["Jump Tokens<br/>Control Flow"]
    Context["Context Tokens<br/>Member Access"]
    Cast["Cast Tokens<br/>Type Conversions"]
    Constant["Constant Tokens<br/>Literal Values"]
    Array["Array Tokens<br/>Collection Operations"]
    Other["Other Tokens<br/>Miscellaneous"]
    
    Token --> Field
    Token --> Function
    Token --> Jump
    Token --> Context
    Token --> Cast
    Token --> Constant
    Token --> Array
    Token --> Other
    
    Field --> LocalVariableToken
    Field --> InstanceVariableToken
    Field --> DefaultVariableToken
    Field --> StateVariableToken
    Field --> OutVariableToken
    
    Function --> FinalFunctionToken
    Function --> VirtualFunctionToken
    Function --> GlobalFunctionToken
    Function --> NativeFunctionToken
    Function --> DelegateFunctionToken
    
    Jump --> JumpToken
    Jump --> JumpIfNotToken
    Jump --> ReturnToken
    Jump --> SwitchToken
    Jump --> CaseToken
    Jump --> IteratorToken
    
    Context --> ContextToken
    Context --> ClassContextToken
    Context --> StructMemberToken
    Context --> InterfaceContextToken
    
    Cast --> PrimitiveCastToken
    Cast --> DynamicCastToken
    Cast --> MetaClassCastToken
    Cast --> InterfaceCastToken
    
    style Token fill:#ff9999
    style Field fill:#99ccff
    style Function fill:#99ccff
    style Jump fill:#99ccff
    style Context fill:#99ccff
```

**Sources:** [src/Core/Tokens/FieldTokens.cs:1-151](), [src/Core/Tokens/FunctionTokens.cs:1-353](), [src/Core/Tokens/JumpTokens.cs:1-737](), [src/Core/Tokens/ContextTokens.cs:1-174](), [src/Core/Tokens/CastTokens.cs:1-319]()

---

## Field Tokens

Field tokens represent references to variables in various scopes. All field tokens inherit from the abstract `FieldToken` class defined in [src/Core/Tokens/FieldTokens.cs:10-26]().

### FieldToken Base Class

```mermaid
graph LR
    Stream["IUnrealStream"]
    ObjectIndex["Object Index<br/>(4-8 bytes)"]
    UObject["UObject Reference"]
    LastField["static LastField<br/>(Track last accessed field)"]
    
    Stream --> ObjectIndex
    ObjectIndex --> UObject
    UObject --> LastField
```

The `FieldToken.Deserialize()` method reads a single object reference and aligns the memory position. The static `LastField` property [src/Core/Tokens/FieldTokens.cs:13]() tracks the most recently accessed field, used by other tokens for context.

**Sources:** [src/Core/Tokens/FieldTokens.cs:10-26]()

### Field Token Types

| Token Class | ExprToken | UnrealScript Syntax | Description |
|------------|-----------|---------------------|-------------|
| `LocalVariableToken` | `LocalVariable` (0x00) | `variableName` | Reference to a local variable declared in the current function |
| `InstanceVariableToken` | `InstanceVariable` (0x01) | `variableName` | Reference to an instance variable, equivalent to `self.variableName` |
| `DefaultVariableToken` | `DefaultVariable` (0x02) | `default.variableName` | Reference to the default value of a class property |
| `StateVariableToken` | `StateVariable` (0x03) | `variableName` | Reference to a variable declared in the current state |
| `OutVariableToken` | `OutVariable` (0x54) | `out paramName` | Reference to an out parameter |
| `BoolVariableToken` | `BoolVariable` (0x38) | `boolExpression` | Boolean cast wrapper around another expression |
| `NativeParameterToken` | `NativeParm` (0x20) | (hidden) | Reference to a native/intrinsic parameter |
| `DelegatePropertyToken` | `DelegateProperty` (0x57) | `delegateName` | Reference to a delegate property |

### Example: DefaultVariableToken

```mermaid
graph LR
    Bytecode["0x02<br/>(DefaultVariable)"]
    ObjectRef["Object Ref<br/>→ Property"]
    
    Bytecode --> Deserialize["Deserialize()"]
    Deserialize --> ObjectRef
    
    Decompile["Decompile()"]
    ObjectRef --> Decompile
    Decompile --> Output["'default.' + Property.Name"]
```

The `DefaultVariableToken` [src/Core/Tokens/FieldTokens.cs:63-70]() deserializes a property reference and decompiles to `default.PropertyName`.

**Sources:** [src/Core/Tokens/FieldTokens.cs:1-151]()

---

## Function Tokens

Function tokens represent function calls and operators. All function tokens inherit from `FunctionToken` [src/Core/Tokens/FunctionTokens.cs:20-163](), which provides operator handling logic.

### Function Call Structure

```mermaid
graph TB
    FuncToken["Function Token"]
    Parms["Parameters"]
    EndParms["EndFunctionParmsToken"]
    
    FuncToken --> Parms
    Parms --> Param1["Parameter 1"]
    Parms --> ParamN["Parameter N"]
    Parms --> EndParms
    
    Param1 --> AnyToken1["Any Token"]
    ParamN --> AnyTokenN["Any Token"]
```

Function tokens deserialize their parameters by calling `DeserializeParms()` [src/Core/Tokens/FunctionTokens.cs:35-40](), which reads tokens until an `EndFunctionParmsToken` is encountered.

**Sources:** [src/Core/Tokens/FunctionTokens.cs:20-163]()

### Function Token Types

| Token Class | ExprToken | Description |
|-------------|-----------|-------------|
| `FinalFunctionToken` | `FinalFunction` (0x1C) | Call to a final (non-virtual) function with direct object reference |
| `VirtualFunctionToken` | `VirtualFunction` (0x1B) | Call to a virtual function by name |
| `GlobalFunctionToken` | `GlobalFunction` (0x47) | Call to a global function, decompiles as `global.FunctionName()` |
| `NativeFunctionToken` | `NativeFunction` (0x72) | Call to a native function, including operators |
| `DelegateFunctionToken` | `DelegateFunction` (0x56) | Call to a delegate function |
| `EndFunctionParmsToken` | `EndFunctionParms` (0x16) | Marker indicating end of function parameters |

### Operator Handling

Function tokens implement three operator patterns:

1. **Pre-Operator** - `operator expression` (e.g., `!condition`)
2. **Operator** - `expression operator expression` (e.g., `a + b`)
3. **Post-Operator** - `expression operator` (e.g., `value++`)

The decompilation logic in [src/Core/Tokens/FunctionTokens.cs:71-99]() uses `NeedsSpace()` to determine if the operator requires whitespace separation (alphanumeric operators like `not` vs. symbolic operators like `!`).

### Example: FinalFunctionToken

```mermaid
graph LR
    OpCode["0x1C<br/>FinalFunction"]
    ObjectRef["UFunction Reference"]
    Params["Parameters..."]
    EndParms["EndFunctionParms"]
    
    OpCode --> ObjectRef
    ObjectRef --> Params
    Params --> EndParms
    
    Decompile["Decompile()"]
    ObjectRef --> CheckType{"Operator?"}
    CheckType -->|Pre| PreOp["DecompilePreOperator()"]
    CheckType -->|Binary| BinOp["DecompileOperator()"]
    CheckType -->|Post| PostOp["DecompilePostOperator()"]
    CheckType -->|Call| Call["DecompileCall()"]
    
    PreOp --> Decompile
    BinOp --> Decompile
    PostOp --> Decompile
    Call --> Decompile
```

**Sources:** [src/Core/Tokens/FunctionTokens.cs:1-353]()

### Super Call Detection

`FinalFunctionToken` implements super call detection in [src/Core/Tokens/FunctionTokens.cs:197-226](). When the function name matches the container function name, it decompiles as:
- `super.FunctionName()` for normal super calls
- `super(ClassName).FunctionName()` for deep super calls to specific ancestor classes

**Sources:** [src/Core/Tokens/FunctionTokens.cs:165-234]()

---

## Jump Tokens

Jump tokens implement control flow constructs including conditionals, loops, and switches. These tokens interact closely with the `NestManager` to reconstruct structured control flow from goto-based bytecode.

### JumpToken Base Class

```mermaid
graph TB
    JumpToken["JumpToken"]
    CodeOffset["CodeOffset: ushort<br/>Target position"]
    
    LinkedIfNest["LinkedIfNest<br/>(For if-else detection)"]
    MarkedAsSwitchBreak["MarkedAsSwitchBreak<br/>(Break vs. case fall-through)"]
    
    JumpToken --> CodeOffset
    JumpToken --> LinkedIfNest
    JumpToken --> MarkedAsSwitchBreak
    
    Deserialize["Deserialize()"]
    PostDeserialized["PostDeserialized()"]
    Decompile["Decompile()"]
    
    CodeOffset --> Deserialize
    CodeOffset --> PostDeserialized
    CodeOffset --> Decompile
    
    PostDeserialized --> Label["Register Jump Label"]
    Decompile --> Analysis["Break Detection<br/>Continue Detection<br/>Else Detection"]
```

The `JumpToken` class [src/Core/Tokens/JumpTokens.cs:83-332]() is the most complex token due to its role in reconstructing high-level control flow from low-level jumps.

**Sources:** [src/Core/Tokens/JumpTokens.cs:83-332]()

### Jump Token Types

| Token Class | ExprToken | UnrealScript Syntax | Behavior |
|-------------|-----------|---------------------|----------|
| `JumpToken` | `Jump` (0x06) | `goto label;` | Unconditional jump to code offset |
| `JumpIfNotToken` | `JumpIfNot` (0x07) | `if(condition)` | Conditional jump with inverted condition |
| `ReturnToken` | `Return` (0x04) | `return expression;` | Return from function with optional value |
| `ReturnNothingToken` | `ReturnNothing` (0x4E) | `return;` | Return with no value (void functions) |
| `SwitchToken` | `Switch` (0x05) | `switch(expression)` | Switch statement header |
| `CaseToken` | `Case` (0x09) | `case value:` / `default:` | Case or default label |
| `IteratorToken` | `Iterator` (0x3D) | `foreach expression` | ForEach loop iterator |
| `DynamicArrayIteratorToken` | `DynArrayIterator` (0x62) | `foreach array(item, index)` | Dynamic array iteration |
| `IteratorNextToken` | `IteratorNext` (0x3E) | `continue;` | Continue to next iteration |
| `IteratorPopToken` | `IteratorPop` (0x3F) | `break;` | Break from loop |
| `GotoLabelToken` | `GotoLabel` (0x0B) | `goto 'label';` | Goto with name expression |
| `LabelTableToken` | `LabelTable` (0x0A) | (hidden) | Table of state labels |
| `StopToken` | `Stop` (0x08) | `stop;` | Stop state execution |
| `FilterEditorOnlyToken` | `FilterEditorOnly` (0x71) | `filtereditoronly { }` | Editor-only code block |

### JumpIfNotToken: If-Else Detection

The `JumpIfNotToken` [src/Core/Tokens/JumpTokens.cs:335-459]() implements sophisticated if-else detection logic:

```mermaid
graph TB
    JumpIfNot["JumpIfNotToken<br/>Position: P1<br/>CodeOffset: P2"]
    Condition["Condition Expression"]
    
    JumpIfNot --> Condition
    
    IfBlock["If Block<br/>(P1 to P2)"]
    PrevToken["Token at P2-1"]
    
    JumpIfNot --> IfBlock
    IfBlock --> PrevToken
    
    Check{"Is PrevToken<br/>a JumpToken?"}
    PrevToken --> Check
    
    Check -->|Yes| ElseBlock["Else Block Detected<br/>Link jump as HasElseNest"]
    Check -->|No| SimpleIf["Simple If<br/>No Else"]
    
    ElseBlock --> NestEnd["Add If NestEnd<br/>with HasElseNest link"]
    SimpleIf --> NestEnd2["Add If NestEnd<br/>No else link"]
```

The detection works by examining the token immediately before the jump target (at `CodeOffset`). If it's a `JumpToken`, the pattern `if(condition) { block1; jump_to_end; } else { block2; }` is detected [src/Core/Tokens/JumpTokens.cs:416-447]().

**Sources:** [src/Core/Tokens/JumpTokens.cs:335-459]()

### JumpToken: Break and Continue Detection

The `JumpToken.Decompile()` method [src/Core/Tokens/JumpTokens.cs:154-281]() implements several heuristics:

1. **Switch Break**: Jump from within a case to the end of the switch [src/Core/Tokens/JumpTokens.cs:164-182]()
2. **ForEach Break**: Jump to `IteratorToken.CodeOffset` [src/Core/Tokens/JumpTokens.cs:184-200]()
3. **ForEach Continue**: Jump to `IteratorNextToken` position [src/Core/Tokens/JumpTokens.cs:202-208]()
4. **Loop Continue**: Jump backward by 10 bytes (pattern recognition) [src/Core/Tokens/JumpTokens.cs:213-217]()
5. **Else Scope**: Jump with `LinkedIfNest` set [src/Core/Tokens/JumpTokens.cs:226-248]()

### Switch Statement Structure

```mermaid
graph TB
    Switch["SwitchToken<br/>Creates Switch NestBegin"]
    Expression["Switch Expression"]
    
    Switch --> Expression
    
    Case1["CaseToken<br/>case value:<br/>Creates Case Nest"]
    CaseBody1["Case Body"]
    Break1["JumpToken<br/>(Detected as break)"]
    
    CaseN["CaseToken<br/>default:<br/>Creates Default NestBegin"]
    CaseBodyN["Default Body"]
    BreakN["JumpToken<br/>(Closes Default + Switch)"]
    
    Switch --> Case1
    Case1 --> CaseBody1
    CaseBody1 --> Break1
    
    Switch --> CaseN
    CaseN --> CaseBodyN
    CaseBodyN --> BreakN
    
    Break1 --> RegisterEnd["TryAddNestEnd(Switch)"]
```

The `SwitchToken` [src/Core/Tokens/JumpTokens.cs:473-543]() creates a switch nest begin, then each `CaseToken` [src/Core/Tokens/JumpTokens.cs:546-574]() creates a case/default nest. Break detection occurs in `JumpToken.Decompile()` when `MarkedAsSwitchBreak` is set or `JumpsOutOfSwitch()` returns true.

**Sources:** [src/Core/Tokens/JumpTokens.cs:1-737]()

---

## Context Tokens

Context tokens represent member access operations (`.` operator) in UnrealScript. They navigate object hierarchies and struct members.

### ContextToken Structure

```mermaid
graph TB
    ContextToken["ContextToken"]
    
    PreContext["Pre-Context Expression<br/>(Object/Struct)"]
    SkipSize["Skip Size: ushort<br/>(Bytes to skip if null)"]
    Property["Property: UField<br/>(Member being accessed)"]
    PropertyType["Property Type: ushort/byte<br/>(Type code)"]
    PostContext["Post-Context Expression<br/>(Member access)"]
    
    ContextToken --> PreContext
    PreContext --> SkipSize
    SkipSize --> Property
    Property --> PropertyType
    PropertyType --> PostContext
    
    Decompile["Decompile()"]
    PostContext --> Decompile
    Decompile --> Output["PreContext.PostContext"]
```

**Sources:** [src/Core/Tokens/ContextTokens.cs:13-74]()

### Context Token Types

| Token Class | ExprToken | UnrealScript Syntax | Description |
|-------------|-----------|---------------------|-------------|
| `ContextToken` | `Context` (0x13) | `object.member` | General member access |
| `ClassContextToken` | `ClassContext` (0x12) | `Class'Pkg.Name'.default.member`<br/>`Class'Pkg.Name'.static.method` | Access to class default/static members, sets `_IsWithinClassContext` flag |
| `InterfaceContextToken` | `InterfaceContext` (0x5D) | `interface.member` | Interface member access (wrapper, transparent) |
| `StructMemberToken` | `StructMember` (0x42) | `struct.field` | Struct field access with additional metadata |

### StructMemberToken Details

The `StructMemberToken` [src/Core/Tokens/ContextTokens.cs:103-171]() has additional complexity:

```mermaid
graph LR
    Property["Property: UField"]
    Struct["Struct: UStruct<br/>(Since v729 / BioShock)"]
    IsCopy["IsCopy: byte<br/>(Since v540)"]
    IsModification["IsModification: byte<br/>(Since v584)"]
    PreContext["Pre-Context Expression"]
    
    Property --> Struct
    Struct --> IsCopy
    IsCopy --> IsModification
    IsModification --> PreContext
```

The `Struct` field [src/Core/Tokens/ContextTokens.cs:110]() was added to resolve ambiguities when accessing members of nested structs. The `IsCopy` and `IsModification` flags [src/Core/Tokens/ContextTokens.cs:112-113]() indicate whether the struct access performs a copy or modification.

**Sources:** [src/Core/Tokens/ContextTokens.cs:1-174]()

---

## Cast Tokens

Cast tokens implement type conversion operations, both implicit and explicit.

### PrimitiveCastToken

```mermaid
graph TB
    OpCode["OpCode Byte"]
    CastOpCode["CastToken enum<br/>(CastOpCode)"]
    Expression["Expression to Cast"]
    
    OpCode --> ReadByte["Read as byte"]
    ReadByte --> CastOpCode
    ReadByte --> Remap["RemapCastToken()<br/>(For UE1 compatibility)"]
    Remap --> CastOpCode
    
    CastOpCode --> Expression
    
    Decompile["Decompile()"]
    CastOpCode --> GetFriendlyName["GetFriendlyCastName()"]
    GetFriendlyName --> TypeName["castTypeName"]
    Expression --> Decompile
    TypeName --> Decompile
    
    Decompile --> Output["'castTypeName(expression)'"]
```

The `PrimitiveCastToken` [src/Core/Tokens/CastTokens.cs:15-273]() handles all primitive type conversions. The `CastToken` enum [src/UnrealTokens.cs:486-538]() defines conversion opcodes like `ByteToInt`, `IntToString`, etc.

**Sources:** [src/Core/Tokens/CastTokens.cs:1-319]()

### Cast Token Types

| Token Class | ExprToken | Description |
|-------------|-----------|-------------|
| `PrimitiveCastToken` | `PrimitiveCast` (0x48) | Primitive type conversion (int, float, string, etc.) |
| `PrimitiveInlineCastToken` | `PrimitiveCast` (0x48) | Inline cast where opcode itself encodes the cast type (UE1) |
| `DynamicCastToken` | `DynamicCast` (0x39) | Runtime type cast: `ClassName(expression)` |
| `MetaClassCastToken` | `MetaCast` (0x13) | Meta-class cast: `Class<ClassName>(expression)` |
| `InterfaceCastToken` | `InterfaceCast` (0x5E) | Interface cast |

### Cast Type Mapping

The `CastTypeNameMap` [src/Core/Tokens/CastTokens.cs:20-61]() provides friendly names for cast operations:

| CastToken | Output Type | Example |
|-----------|-------------|---------|
| `ByteToInt` | `"int"` | `int(byteValue)` |
| `StringToFloat` | `"float"` | `float("3.14")` |
| `RotatorToVector` | `"Vector"` | `Vector(rotatorValue)` |
| `DelegateToString` | `"string"` | `string(delegateRef)` |

### Implicit Cast Suppression

The decompiler suppresses certain implicit casts to improve readability [src/Core/Tokens/CastTokens.cs:96-104]():
- `InterfaceToObject` and `ObjectToInterface` are transparent (no cast syntax emitted)

**Sources:** [src/Core/Tokens/CastTokens.cs:1-319](), [src/UnrealTokens.cs:486-538]()

---

## Constant Tokens

Constant tokens represent literal values embedded in the bytecode. Each constant token deserializes its value from the stream and decompiles to the appropriate literal syntax.

### Constant Token Reference

| Token Class | ExprToken | Serialized Data | Decompiled Output |
|-------------|-----------|-----------------|-------------------|
| `IntConstToken` | `IntConst` (0x1F) | `int32` | `1234` |
| `IntZeroToken` | `IntZero` (0x25) | (none) | `0` |
| `IntOneToken` | `IntOne` (0x26) | (none) | `1` |
| `FloatConstToken` | `FloatConst` (0x1E) | `float` | `3.14` |
| `ByteConstToken` | `ByteConst` (0x24) | `byte` | `255` |
| `IntConstByteToken` | `IntConstByte` (0x2E) | `byte` | `100` |
| `TrueToken` | `True` (0x27) | (none) | `true` |
| `FalseToken` | `False` (0x28) | (none) | `false` |
| `StringConstToken` | `StringConst` (0x1F) | `FString` | `"Hello"` |
| `UnicodeStringConstToken` | `UnicodeStringConst` (0x41) | `FString` (unicode) | `"Unicode"` |
| `NameConstToken` | `NameConst` (0x22) | `FName` | `'NameValue'` |
| `ObjectConstToken` | `ObjectConst` (0x21) | `UObject*` | `Class'Package.Name'` |
| `RotationConstToken` | `RotationConst` (0x23) | `int32 x3` (Pitch, Yaw, Roll) | `rot(0, 0, 0)` |
| `VectorConstToken` | `VectorConst` (0x24) | `float x3` (X, Y, Z) | `vect(0.0, 0.0, 0.0)` |
| `NoObjectToken` | `NoObject` (0x2A) | (none) | `none` |
| `NothingToken` | `Nothing` (0x0A) | (none) | (empty) |
| `SelfToken` | `Self` (0x17) | (none) | `self` |

### Special Constant Tokens

**`NothingToken`** [src/Core/Tokens/OtherTokens.cs:14-17]() represents:
- Optional parameters with no default value
- Empty expressions

**`EmptyParmToken`** [src/Core/Tokens/OtherTokens.cs:30-37]() represents skipped parameters in function calls (e.g., `Call(1,, 3)` where the second parameter is empty). Decompiles to `","`.

**`NoObjectToken`** and **`EmptyDelegateToken`** both represent `none` in different contexts.

**Sources:** Various token files in `src/Core/Tokens/`

---

## Array and Collection Tokens

Dynamic array operations are represented by specialized tokens that decompile to array method calls.

### Array Token Reference

| Token Class | ExprToken | UnrealScript Syntax | Description |
|-------------|-----------|---------------------|-------------|
| `ArrayElementToken` | `ArrayElement` (0x1A) | `array[index]` | Fixed-size array element access |
| `DynArrayElementToken` | `DynArrayElement` (0x11) | `dynArray[index]` | Dynamic array element access |
| `DynArrayLengthToken` | `DynArrayLength` (0x46) | `array.Length` | Get dynamic array length |
| `DynArrayInsertToken` | `DynArrayInsert` (0x51) | `array.Insert(index, count)` | Insert elements |
| `DynArrayRemoveToken` | `DynArrayRemove` (0x52) | `array.Remove(index, count)` | Remove elements |
| `DynArrayAddToken` | `DynArrayAdd` (0x67) | `array.Add(count)` | Add elements |
| `DynArrayAddItemToken` | `DynArrayAddItem` (0x68) | `array.AddItem(item)` | Add single item |
| `DynArrayRemoveItemToken` | `DynArrayRemoveItem` (0x69) | `array.RemoveItem(item)` | Remove single item |
| `DynArrayInsertItemToken` | `DynArrayInsertItem` (0x6A) | `array.InsertItem(index, item)` | Insert single item |
| `DynArrayFindToken` | `DynArrayFind` (0x59) | `array.Find(item)` | Find item in array |
| `DynArrayFindStructToken` | `DynArrayFindStruct` (0x5A) | `array.Find(propertyName, value)` | Find struct by property |
| `DynArraySortToken` | `DynArraySort` (0x6C) | `array.Sort(comparator)` | Sort array |
| `DynArrayEmptyToken` | `DynArrayEmpty` (0x6D) | `array.Empty()` | Clear array |

### Example: DynArrayFindStructToken

```mermaid
graph LR
    OpCode["0x5A<br/>DynArrayFindStruct"]
    Array["Array Expression"]
    Property["Property Name"]
    Value["Search Value"]
    
    OpCode --> Array
    Array --> Property
    Property --> Value
    
    Decompile["Decompile()"]
    Array --> Decompile
    Property --> Decompile
    Value --> Decompile
    
    Decompile --> Output["array.Find(property, value)"]
```

**Sources:** Array token implementations across `src/Core/Tokens/`

---

## Assignment Tokens

Assignment operations use specialized tokens based on the type being assigned.

| Token Class | ExprToken | UnrealScript Syntax | Description |
|-------------|-----------|---------------------|-------------|
| `LetToken` | `Let` (0x0F) | `variable = expression;` | General assignment |
| `LetBoolToken` | `LetBool` (0x14) | `boolVar = boolExpr;` | Boolean assignment |
| `LetDelegateToken` | `LetDelegate` (0x58) | `delegate = delegateExpr;` | Delegate assignment |

The distinction between assignment token types exists for optimization in the UnrealScript VM, but all decompile to standard assignment syntax.

**Sources:** Assignment token implementations in `src/Core/Tokens/`

---

## Structural Tokens

These tokens provide structural information but don't directly decompile to source code.

| Token Class | ExprToken | Purpose |
|-------------|-----------|---------|
| `DebugInfoToken` | `DebugInfo` (0x53) | Marks line number and control context (if, while, return, etc.) |
| `LineNumberToken` | `LineNumber` (0x15) | Records source line number (older UE versions) |
| `EndOfScriptToken` | `EndOfScript` (0x65) | Marks end of bytecode stream |
| `BeginFunctionToken` | `BeginFunction` (0x14) | Records function stack frame size |
| `SkipToken` | `Skip` (0x18) | Marks code size to skip (for short-circuit evaluation) |
| `EndParmValueToken` | `EndParmValue` (0x15) | Marks end of default parameter value |
| `EatReturnValueToken` | `EatReturnValue` (0x0E) | Discards function return value |

### DebugInfoToken

The `DebugInfoToken` [src/Core/Tokens/OtherTokens.cs:314-361]() records debug information:

```mermaid
graph LR
    Version["Version: int<br/>(Usually 100)"]
    Line["Line: int"]
    TextPos["TextPos: int"]
    OpCode["OpCode: DebugInfo enum<br/>Or OpCodeText: string"]
    
    Version --> Line
    Line --> TextPos
    TextPos --> OpCode
```

The `DebugInfo` enum [src/UnrealTokens.cs:540-576]() indicates the control flow context (Let, SimpleIf, Switch, While, Return, etc.). This token is automatically skipped during decompilation but is used by the `DeserializeDebugToken()` method [src/ByteCodeDecompiler.cs:166-199]() to detect and deserialize debug tokens after function calls.

**Sources:** [src/Core/Tokens/OtherTokens.cs:314-361](), [src/UnrealTokens.cs:540-576](), [src/ByteCodeDecompiler.cs:166-199]()

---

## Comparison and Delegate Tokens

These tokens handle special comparison operations.

| Token Class | ExprToken | Decompiled Output |
|-------------|-----------|-------------------|
| `StructCmpEqToken` | `StructCmpEq` (0x3C) | `struct1 == struct2` |
| `StructCmpNeToken` | `StructCmpNe` (0x3D) | `struct1 != struct2` |
| `DelegateCmpEqToken` | `DelegateCmpEq` (0x4F) | `delegate1 == delegate2` |
| `DelegateCmpNeToken` | `DelegateCmpNe` (0x50) | `delegate1 != delegate2` |
| `DelegateFunctionCmpEqToken` | `DelegateFunctionCmpEq` (0x51) | `delegate == function` |
| `DelegateFunctionCmpNeToken` | `DelegateFunctionCmpNe` (0x52) | `delegate != function` |

All comparison tokens deserialize two operand expressions and an `EndFunctionParmsToken`, then decompile to the appropriate comparison syntax.

**Sources:** [src/Core/Tokens/OtherTokens.cs:79-167]()

---

## Special Operation Tokens

### AssertToken

The `AssertToken` [src/Core/Tokens/OtherTokens.cs:46-77]() implements assertion checking:

```mermaid
graph LR
    Line["Line: ushort"]
    IsDebug["IsDebug: byte<br/>(Since v200)"]
    Condition["Condition Expression"]
    
    Line --> IsDebug
    IsDebug --> Condition
    
    Decompile["assert(condition)"]
```

### NewToken

The `NewToken` [src/Core/Tokens/OtherTokens.cs:226-312]() implements object instantiation with the syntax:
```
new [(outer [, name [, flags]])] class [(template)]
```

It deserializes five expressions in sequence:
1. Outer object (optional)
2. Object name (optional)
3. Object flags (optional)
4. Class reference
5. Template object (optional, UE3 only)

The decompiler intelligently formats the output by omitting empty optional parameters.

### ConditionalToken

The conditional (ternary) operator `condition ? trueExpr : falseExpr` is represented by a token that deserializes three expressions in sequence.

**Sources:** [src/Core/Tokens/OtherTokens.cs:1-383]()

---

## Token Memory Alignment

Tokens must align the decompiler's `ScriptPosition` after deserializing data to track the correct position in the bytecode stream. The `UByteCodeDecompiler` provides alignment methods:

| Method | Purpose |
|--------|---------|
| `AlignSize(int size)` | Advance position by specified byte count |
| `AlignNameSize()` | Advance position by size of FName (4 or 8 bytes depending on version) |
| `AlignObjectSize()` | Advance position by size of object reference (4 or 8 bytes depending on version) |

The alignment sizes are configured in `SetupMemorySizes()` [src/ByteCodeDecompiler.cs:72-96]() based on package version:
- **Name Size**: 4 bytes (UE1/UE2) or 8 bytes (UE3+, includes name number)
- **Object Size**: 4 bytes (32-bit) or 8 bytes (64-bit, since version 587)

**Sources:** [src/ByteCodeDecompiler.cs:72-115]()

---

## Token Factory and Registration

Tokens are instantiated by the `TokenFactory` class, which maps bytecode opcodes to token types.

### Token Registration

Token types are registered using the `[ExprToken]` attribute:

```csharp
[ExprToken(ExprToken.LocalVariable)]
public class LocalVariableToken : FieldToken { }
```

The `ExprTokenAttribute` [src/ObjectModel/Annotations/ExprTokenAttribute.cs]() associates the class with an opcode value from the `ExprToken` enum [src/UnrealTokens.cs:6-480]().

### Native Function Tokens

Native functions use a special token creation path:

```mermaid
graph TB
    OpCode["OpCode Byte"]
    
    Check{"OpCode<br/>< ExtendedNative?"}
    OpCode --> Check
    
    Check -->|Yes| Direct["CreateToken<Token>(opCode)"]
    Check -->|No| CheckNative{"OpCode<br/>>= FirstNative?"}
    
    CheckNative -->|Yes| Native["CreateNativeToken(opCode)"]
    CheckNative -->|No| Extended["Read Extension Byte<br/>nativeIndex = ((opCode-0x60)<<8) | ext"]
    
    Extended --> Native
    
    Native --> Lookup["NativeTableItem.Get(nativeIndex)"]
    Lookup --> CreateNative["new NativeFunctionToken<br/>{ NativeItem = item }"]
```

The token factory handles three opcode ranges [src/ByteCodeDecompiler.cs:201-218]():
1. **0x00-0x5F**: Standard expression tokens
2. **0x60-0x6F**: Extended native (requires additional byte to form 16-bit native index)
3. **0x70-0xFF**: Direct native function call

**Sources:** [src/ByteCodeDecompiler.cs:201-218]()

---

## Token Decompilation Patterns

### Recursive Decompilation

Most tokens decompile by recursively calling `DecompileNext()` on child tokens:

```csharp
public override string Decompile()
{
    return $"{DecompileNext()} == {DecompileNext()}";
}
```

This pattern enables compositional decompilation where complex expressions are built from simpler sub-expressions.

### Semicolon Marking

Tokens that represent complete statements call `MarkSemicolon()` [src/ByteCodeDecompiler.cs:449-452]() to indicate that the decompiler should append a semicolon after the statement:

```csharp
Decompiler.MarkSemicolon();
return "return";
```

### Comment Injection

Tokens can inject comments into the decompiled output using `PreComment` and `PostComment` [src/ByteCodeDecompiler.cs:446-447]():

```csharp
Decompiler.PreComment = "// End:0x{CodeOffset:X2}";
```

**Sources:** [src/ByteCodeDecompiler.cs:446-457]()

---

## Error Handling Tokens

| Token Class | Usage |
|-------------|-------|
| `BadToken` | Instantiated when an invalid opcode is encountered, logs assertion failure |
| `UnresolvedToken` | Placeholder for opcodes that haven't been implemented yet |
| `UndefinedVariableToken` | Represents a reference that failed to resolve |

All error tokens decompile to empty strings or comments to prevent crashes while indicating problems in the output.

**Sources:** [src/Core/Tokens/Token.cs:182-208]()

---

## Token Visitor Pattern

Tokens implement the visitor pattern through the `IAcceptable` interface [src/Core/Tokens/Token.cs:153-161]():

```csharp
public void Accept(IVisitor visitor)
{
    visitor.Visit(this);
}

public TResult Accept<TResult>(IVisitor<TResult> visitor)
{
    return visitor.Visit(this);
}
```

This allows external code to traverse token trees without modifying token classes, enabling analysis tools and custom decompilation backends.

**Sources:** [src/Core/Tokens/Token.cs:153-161]()

---

## Complete Token Type Mapping

The following table maps all `ExprToken` enum values to their corresponding token classes:

| ExprToken Value | Opcode Range | Token Class | Category |
|-----------------|--------------|-------------|----------|
| `LocalVariable` | 0x00 | `LocalVariableToken` | Field |
| `InstanceVariable` | 0x01 | `InstanceVariableToken` | Field |
| `DefaultVariable` | 0x02 | `DefaultVariableToken` | Field |
| `StateVariable` | 0x03 | `StateVariableToken` | Field |
| `Return` | 0x04 | `ReturnToken` | Jump |
| `Switch` | 0x05 | `SwitchToken` | Jump |
| `Jump` | 0x06 | `JumpToken` | Jump |
| `JumpIfNot` | 0x07 | `JumpIfNotToken` | Jump |
| `Stop` | 0x08 | `StopToken` | Jump |
| `Assert` | 0x09 | `AssertToken` | Other |
| `Case` | 0x0A | `CaseToken` | Jump |
| `Nothing` | 0x0B | `NothingToken` | Other |
| `LabelTable` | 0x0C | `LabelTableToken` | Jump |
| `GotoLabel` | 0x0D | `GotoLabelToken` | Jump |
| `EatReturnValue` | 0x0E | `EatReturnValueToken` | Other |
| `Let` | 0x0F | `LetToken` | Assignment |
| `DynArrayElement` | 0x11 | `DynArrayElementToken` | Array |
| `New` | 0x12 | `NewToken` | Other |
| `ClassContext` | 0x13 | `ClassContextToken` | Context |
| `MetaCast` | 0x13 | `MetaClassCastToken` | Cast |
| `LetBool` | 0x14 | `LetBoolToken` | Assignment |
| `BeginFunction` | 0x14 | `BeginFunctionToken` | Structural |
| `LineNumber` | 0x15 | `LineNumberToken` | Structural |
| `EndParmValue` | 0x15 | `EndParmValueToken` | Structural |
| `EndFunctionParms` | 0x16 | `EndFunctionParmsToken` | Structural |
| `Self` | 0x17 | `SelfToken` | Constant |
| `Skip` | 0x18 | `SkipToken` | Structural |
| `Context` | 0x19 | `ContextToken` | Context |
| `ArrayElement` | 0x1A | `ArrayElementToken` | Array |
| `VirtualFunction` | 0x1B | `VirtualFunctionToken` | Function |
| `FinalFunction` | 0x1C | `FinalFunctionToken` | Function |
| `IntConst` | 0x1D | `IntConstToken` | Constant |
| `FloatConst` | 0x1E | `FloatConstToken` | Constant |
| `StringConst` | 0x1F | `StringConstToken` | Constant |
| `ObjectConst` | 0x20 | `ObjectConstToken` | Constant |
| `NameConst` | 0x21 | `NameConstToken` | Constant |
| `RotationConst` | 0x22 | `RotationConstToken` | Constant |
| `VectorConst` | 0x23 | `VectorConstToken` | Constant |
| `ByteConst` | 0x24 | `ByteConstToken` | Constant |
| `IntZero` | 0x25 | `IntZeroToken` | Constant |
| `IntOne` | 0x26 | `IntOneToken` | Constant |
| `True` | 0x27 | `TrueToken` | Constant |
| `False` | 0x28 | `FalseToken` | Constant |
| `NativeParm` | 0x29 | `NativeParameterToken` | Field |
| `NoObject` | 0x2A | `NoObjectToken` | Constant |
| `ResizeString` | 0x2C | `ResizeStringToken` | Other |
| `IntConstByte` | 0x2D | `IntConstByteToken` | Constant |
| `BoolVariable` | 0x2E | `BoolVariableToken` | Field |
| `DynamicCast` | 0x2F | `DynamicCastToken` | Cast |
| `Iterator` | 0x30 | `IteratorToken` | Jump |
| `IteratorPop` | 0x31 | `IteratorPopToken` | Jump |
| `IteratorNext` | 0x32 | `IteratorNextToken` | Jump |
| `StructCmpEq` | 0x33 | `StructCmpEqToken` | Comparison |
| `StructCmpNe` | 0x34 | `StructCmpNeToken` | Comparison |
| `UnicodeStringConst` | 0x35 | `UnicodeStringConstToken` | Constant |
| `StructMember` | 0x36 | `StructMemberToken` | Context |
| `DynArrayLength` | 0x37 | `DynArrayLengthToken` | Array |
| `GlobalFunction` | 0x38 | `GlobalFunctionToken` | Function |
| `PrimitiveCast` | 0x39 | `PrimitiveCastToken` | Cast |
| `ReturnNothing` | 0x3A | `ReturnNothingToken` | Jump |
| `DelegateCmpEq` | 0x3B | `DelegateCmpEqToken` | Comparison |
| `DelegateCmpNe` | 0x3C | `DelegateCmpNeToken` | Comparison |
| `DelegateFunctionCmpEq` | 0x3D | `DelegateFunctionCmpEqToken` | Comparison |
| `DelegateFunctionCmpNe` | 0x3E | `DelegateFunctionCmpNeToken` | Comparison |
| `EmptyDelegate` | 0x3F | `EmptyDelegateToken` | Constant |
| `DynArrayInsert` | 0x40 | `DynArrayInsertToken` | Array |
| `DynArrayRemove` | 0x41 | `DynArrayRemoveToken` | Array |
| `DebugInfo` | 0x42 | `DebugInfoToken` | Structural |
| `DelegateFunction` | 0x43 | `DelegateFunctionToken` | Function |
| `DelegateProperty` | 0x44 | `DelegatePropertyToken` | Field |
| `LetDelegate` | 0x45 | `LetDelegateToken` | Assignment |
| `Conditional` | 0x46 | `ConditionalToken` | Other |
| `DynArrayFind` | 0x47 | `DynArrayFindToken` | Array |
| `DynArrayFindStruct` | 0x48 | `DynArrayFindStructToken` | Array |
| `OutVariable` | 0x49 | `OutVariableToken` | Field |
| `DefaultParmValue` | 0x4A | `DefaultParameterToken` | Field |
| `EmptyParmValue` | 0x4B | `EmptyParmToken` | Other |
| `InstanceDelegate` | 0x4C | `InstanceDelegateToken` | Field |
| `InterfaceContext` | 0x4D | `InterfaceContextToken` | Context |
| `InterfaceCast` | 0x4E | `InterfaceCastToken` | Cast |
| `EndOfScript` | 0x4F | `EndOfScriptToken` | Structural |
| `DynArrayAdd` | 0x50 | `DynArrayAddToken` | Array |
| `DynArrayAddItem` | 0x51 | `DynArrayAddItemToken` | Array |
| `DynArrayRemoveItem` | 0x52 | `DynArrayRemoveItemToken` | Array |
| `DynArrayInsertItem` | 0x53 | `DynArrayInsertItemToken` | Array |
| `DynArrayIterator` | 0x54 | `DynamicArrayIteratorToken` | Jump |
| `DynArraySort` | 0x55 | `DynArraySortToken` | Array |
| `DynArrayEmpty` | 0x56 | `DynArrayEmptyToken` | Array |
| `FilterEditorOnly` | 0x57 | `FilterEditorOnlyToken` | Jump |
| `NativeFunction` | 0x70-0xFF | `NativeFunctionToken` | Function |
| `ExtendedNative` | 0x60-0x6F | `NativeFunctionToken` | Function |

**Sources:** [src/UnrealTokens.cs:6-480](), all token implementation files in `src/Core/Tokens/`