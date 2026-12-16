<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 2 Core Architecture · fetched 2026-11-16 -->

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

