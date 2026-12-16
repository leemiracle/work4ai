<!-- source: DeepWiki mcp.deepwiki.com · repo EliotVU/Unreal-Library · page 3 Deserialization System · fetched 2026-11-16 -->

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

