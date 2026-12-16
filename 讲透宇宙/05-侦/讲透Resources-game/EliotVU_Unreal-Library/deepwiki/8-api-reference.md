<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 8 API Reference · fetched 2026-11-16 -->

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

