<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 3 Reading Assemblies · fetched 2026-11-16 -->

# Reading Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)

</details>



## Purpose and Scope

This page provides a comprehensive guide to loading and reading .NET assemblies and modules using dnlib. It covers the main entry points for loading from various sources (files, byte arrays, memory, streams), the underlying read pipeline architecture, and configuration options.

For detailed information about specific topics:
- For details on `ModuleDefMD.Load()` methods, `ModuleCreationOptions`, and `ModuleContext`, see [Loading Modules and Assemblies](#3.1)
- For information about lazy loading strategies and performance optimization, see [Lazy Loading and Performance](#3.2)
- For low-level metadata reading details including `TablesStream` and heap structures, see [Metadata Tables and Streams](#3.3)

---

## Assembly vs Module Distinction

In .NET, an **assembly** is a logical grouping that can contain one or more **modules**. Most assemblies are single-module assemblies where the assembly and module are effectively the same file. However, multi-module assemblies are possible.

| Concept | Class | Description |
|---------|-------|-------------|
| Assembly | `AssemblyDef` | Contains metadata from the Assembly table. Can have multiple modules. |
| Module | `ModuleDef` / `ModuleDefMD` | Contains metadata from the Module table. Represents a single PE file. |
| Manifest Module | First module in `AssemblyDef.Modules` | The main module that contains the assembly manifest. |

When loading a `.dll` or `.exe` file:
- If it contains an Assembly table row, you get an `AssemblyDef` with its manifest `ModuleDef`
- If it contains no Assembly table row, you get only a `ModuleDef` (a netmodule)

**Sources:** [src/DotNet/ModuleDef.cs:1-100](), [src/DotNet/AssemblyDef.cs:1-100]()

---

## Loading Entry Points

dnlib provides two primary classes for loading .NET files:

### ModuleDefMD.Load() Methods

`ModuleDefMD` is the main class for loading and reading .NET modules. It represents a module loaded from metadata (MD). The class provides numerous static `Load()` methods for different input sources.

```mermaid
graph TB
    File["File Path<br/>(string)"]
    Bytes["Byte Array<br/>(byte[])"]
    Memory["Memory Address<br/>(IntPtr)"]
    Stream["Stream<br/>(Stream)"]
    Reflection["Reflection Module<br/>(System.Reflection.Module)"]
    IPE["PE Image<br/>(IPEImage)"]
    Meta["Metadata<br/>(MetadataBase)"]
    
    File --> LoadFile["ModuleDefMD.Load(string, options)"]
    Bytes --> LoadBytes["ModuleDefMD.Load(byte[], options)"]
    Memory --> LoadMem["ModuleDefMD.Load(IntPtr, options)"]
    Stream --> LoadStream["ModuleDefMD.Load(Stream, options)"]
    Reflection --> LoadRefl["ModuleDefMD.Load(Module, options)"]
    IPE --> LoadPE["ModuleDefMD.Load(IPEImage, options)"]
    Meta --> LoadMeta["ModuleDefMD.Load(MetadataBase, options)"]
    
    LoadFile --> Result["ModuleDefMD"]
    LoadBytes --> Result
    LoadMem --> Result
    LoadStream --> Result
    LoadRefl --> Result
    LoadPE --> Result
    LoadMeta --> Result
    
    Result --> Assembly["Access via<br/>.Assembly property"]
```

**Primary Load Methods:**

| Method Signature | Source | Line Reference |
|------------------|--------|----------------|
| `Load(string fileName, ModuleCreationOptions options)` | File on disk | [src/DotNet/ModuleDefMD.cs:152]() |
| `Load(byte[] data, ModuleCreationOptions options)` | Byte array in memory | [src/DotNet/ModuleDefMD.cs:168]() |
| `Load(IntPtr addr, ModuleCreationOptions options)` | Memory address | [src/DotNet/ModuleDefMD.cs:259]() |
| `Load(Stream stream, ModuleCreationOptions options)` | Stream (reads all bytes) | [src/DotNet/ModuleDefMD.cs:332]() |
| `Load(System.Reflection.Module mod, ModuleCreationOptions options)` | Reflection module | [src/DotNet/ModuleDefMD.cs:191]() |
| `Load(IPEImage peImage, ModuleCreationOptions options)` | Pre-parsed PE image | [src/DotNet/ModuleDefMD.cs:282]() |

**Sources:** [src/DotNet/ModuleDefMD.cs:138-343]()

### AssemblyDef.Load() Methods

`AssemblyDef.Load()` methods are convenience wrappers that load a module and return its assembly. They throw `BadImageFormatException` if the loaded module is a netmodule (no assembly metadata).

```mermaid
graph LR
    AsmLoad["AssemblyDef.Load(fileName, options)"]
    ModLoad["ModuleDefMD.Load(fileName, options)"]
    ModInst["ModuleDefMD instance"]
    AsmProp["module.Assembly"]
    AsmInst["AssemblyDef instance"]
    Check{"Assembly<br/>exists?"}
    
    AsmLoad --> ModLoad
    ModLoad --> ModInst
    ModInst --> AsmProp
    AsmProp --> Check
    Check -->|"Yes"| AsmInst
    Check -->|"No"| Error["BadImageFormatException"]
```

**Sources:** [src/DotNet/AssemblyDef.cs:352-501]()

---

## The Read Pipeline Architecture

When you call `ModuleDefMD.Load()`, dnlib executes a multi-stage pipeline to parse the PE file and construct the in-memory metadata model.

### High-Level Pipeline Stages

```mermaid
flowchart TD
    Start["Load Source<br/>(file/bytes/address)"]
    
    Stage1["Stage 1: PE Parsing<br/>MetadataFactory.Load()"]
    Stage2["Stage 2: Metadata Creation<br/>MetadataBase construction"]
    Stage3["Stage 3: Module Creation<br/>ModuleDefMD constructor"]
    Stage4["Stage 4: Stream Access<br/>TablesStream, StringsStream, etc."]
    Stage5["Stage 5: Lazy Initialization<br/>SimpleLazyList creation"]
    
    Result["ModuleDefMD instance<br/>(ready for use)"]
    
    Start --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
    Stage5 --> Result
    
    Stage1 -.-> PE["IPEImage<br/>PE structure"]
    Stage2 -.-> Meta["MetadataBase<br/>CLR header + streams"]
    Stage3 -.-> Init["Initialize()<br/>Allocate SimpleLazyLists"]
    Stage4 -.-> Tables["64 metadata tables<br/>accessible via TablesStream"]
    Stage5 -.-> Lists["SimpleLazyList fields<br/>for all table types"]
```

**Sources:** [src/DotNet/ModuleDefMD.cs:138-383](), [src/DotNet/ModuleDefMD.cs:506-539]()

### Detailed Read Pipeline Components

The following diagram maps the natural language concepts to specific code entities in the read pipeline:

```mermaid
graph TB
    subgraph "Input Layer"
        PEFile["PE File<br/>(.dll / .exe)"]
    end
    
    subgraph "PE Parsing Layer"
        PEImage["IPEImage<br/>(PE parser interface)"]
        NTHeaders["ImageNTHeaders<br/>(FileHeader + OptionalHeader)"]
        CLRHeader["ImageCor20Header<br/>(.NET header)"]
    end
    
    subgraph "Metadata Layer"
        MetaFactory["MetadataFactory.Load()<br/>(static factory)"]
        MetaBase["MetadataBase<br/>(metadata container)"]
        TablesStream["TablesStream<br/>(#~ or #- stream)"]
        StringsStream["StringsStream<br/>(#Strings heap)"]
        BlobStream["BlobStream<br/>(#Blob heap)"]
        GuidStream["GuidStream<br/>(#GUID heap)"]
        USStream["USStream<br/>(#US heap)"]
    end
    
    subgraph "Module Construction Layer"
        ModuleDefMD["ModuleDefMD<br/>(main module class)"]
        Constructor["ModuleDefMD constructor<br/>(line 358)"]
        Initialize["Initialize()<br/>(line 506)"]
    end
    
    subgraph "Lazy List Initialization"
        ListTypeDef["listTypeDefMD<br/>SimpleLazyList&lt;TypeDefMD&gt;"]
        ListMethodDef["listMethodDefMD<br/>SimpleLazyList&lt;MethodDefMD&gt;"]
        ListFieldDef["listFieldDefMD<br/>SimpleLazyList&lt;FieldDefMD&gt;"]
        ListOthers["... (18 more SimpleLazyLists)"]
    end
    
    subgraph "Public API Layer"
        Types["Types property<br/>(LazyList&lt;TypeDef&gt;)"]
        Resources["Resources property<br/>(ResourceCollection)"]
        Assembly["Assembly property<br/>(AssemblyDef)"]
    end
    
    PEFile --> MetaFactory
    MetaFactory --> PEImage
    PEImage --> NTHeaders
    PEImage --> CLRHeader
    
    MetaFactory --> MetaBase
    MetaBase --> TablesStream
    MetaBase --> StringsStream
    MetaBase --> BlobStream
    MetaBase --> GuidStream
    MetaBase --> USStream
    
    MetaBase --> Constructor
    Constructor --> Initialize
    
    Initialize --> ListTypeDef
    Initialize --> ListMethodDef
    Initialize --> ListFieldDef
    Initialize --> ListOthers
    
    ModuleDefMD --> Types
    ModuleDefMD --> Resources
    ModuleDefMD --> Assembly
```

**Key Classes and Their Roles:**

| Class | Location | Purpose |
|-------|----------|---------|
| `MetadataFactory` | PE parsing layer | Static factory that creates `MetadataBase` from various sources |
| `MetadataBase` | [src/DotNet/ModuleDefMD.cs:28]() | Contains `IPEImage` and provides access to metadata streams |
| `TablesStream` | [src/DotNet/ModuleDefMD.cs:84]() | Provides access to 64 metadata tables defined in ECMA-335 |
| `ModuleDefMD` | [src/DotNet/ModuleDefMD.cs:26]() | Main class representing a loaded module with metadata |
| `SimpleLazyList<T>` | [src/DotNet/ModuleDefMD.cs:34-58]() | Lazy-initialized lists for each metadata table type |

**Sources:** [src/DotNet/ModuleDefMD.cs:26-539]()

---

## Configuration: ModuleCreationOptions and ModuleContext

### ModuleCreationOptions

The `ModuleCreationOptions` class controls how modules are loaded and initialized. All `Load()` methods accept an optional `ModuleCreationOptions` parameter.

**Key Properties:**

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `Context` | `ModuleContext` | `null` | Provides shared assembly resolver and caches |
| `Runtime` | `CLRRuntimeReaderKind` | `CLR` | Specifies CLR vs Mono runtime metadata parsing |
| `TryToLoadPdbFromDisk` | `bool` | `true` | Whether to automatically search for PDB files |
| `PdbFileOrData` | `object` | `null` | Explicit PDB file path, byte array, or stream |
| `PdbOptions` | `PdbReaderOptions` | Default | Controls PDB reading behavior |
| `CorLibAssemblyRef` | `AssemblyRef` | Auto-detected | Override for core library reference |

**Sources:** [src/DotNet/ModuleDefMD.cs:142-152](), [src/DotNet/ModuleDefMD.cs:364-382]()

### ModuleContext

`ModuleContext` is a shared context object that provides:
- `AssemblyResolver`: For resolving assembly references across multiple modules
- Type caching: Shared caches to improve resolution performance
- Common configuration: Settings that apply to multiple modules

When loading multiple related modules, using the same `ModuleContext` enables:
- Shared assembly resolver cache (avoids re-loading assemblies)
- Cross-module type resolution
- Consistent configuration

**Sources:** [src/DotNet/ModuleDef.cs:418-427]()

---

## Loading Process Details

### Initialization Sequence

When `ModuleDefMD.Load()` is called, the following initialization occurs:

```mermaid
sequenceDiagram
    participant Client
    participant Load as "ModuleDefMD.Load()"
    participant Factory as "MetadataFactory"
    participant Ctor as "ModuleDefMD()"
    participant Init as "Initialize()"
    participant InitRow as "InitializeFromRawRow()"
    participant PDB as "InitializePdb()"
    
    Client->>Load: Load(fileName, options)
    Load->>Factory: MetadataFactory.Load(fileName, runtime)
    Factory-->>Load: MetadataBase instance
    Load->>Ctor: new ModuleDefMD(metadata, options)
    Ctor->>Init: Initialize()
    Init->>Init: Create SimpleLazyLists for 64 tables
    Init->>Init: Allocate RID counters
    Init-->>Ctor: Lists initialized
    Ctor->>InitRow: InitializeFromRawRow()
    InitRow->>InitRow: Read Module table row 1
    InitRow->>InitRow: Set Generation, Name, Mvid, etc.
    InitRow-->>Ctor: Properties set
    Ctor->>Ctor: Set Kind, Characteristics, etc. from PE headers
    Ctor->>PDB: InitializePdb(options)
    PDB->>PDB: Create SymbolReader if PDB requested
    PDB->>PDB: Call LoadPdb(symbolReader)
    PDB-->>Ctor: PDB loaded (if available)
    Ctor-->>Load: ModuleDefMD instance
    Load-->>Client: Ready module
```

**Sources:** [src/DotNet/ModuleDefMD.cs:358-382](), [src/DotNet/ModuleDefMD.cs:506-539]()

### What Gets Loaded Immediately

When a module is loaded, dnlib performs **minimal eager loading**:

**Loaded Immediately:**
- PE file structure (headers, sections)
- CLR metadata header
- Metadata stream locations and sizes
- Module table row 1 (module name, MVID, etc.)
- `SimpleLazyList` allocations for all 64 metadata tables
- Basic assembly information (if Assembly table present)
- PDB file (if `TryToLoadPdbFromDisk` is true or PDB explicitly provided)

**NOT Loaded Immediately (Lazy):**
- Individual types (`TypeDef` instances)
- Methods, fields, properties, events
- Method bodies (CIL instructions)
- Custom attributes
- Signatures (parsed on first access)

This lazy loading strategy is critical for performance when working with large assemblies. See [Lazy Loading and Performance](#3.2) for details.

**Sources:** [src/DotNet/ModuleDefMD.cs:358-383]()

---

## Accessing Loaded Metadata

Once a `ModuleDefMD` is loaded, metadata is accessed through properties and methods:

### Core Properties

| Property | Type | Purpose | Lazy? |
|----------|------|---------|-------|
| `TablesStream` | `TablesStream` | Low-level access to 64 metadata tables | No |
| `StringsStream` | `StringsStream` | Access to #Strings heap | No |
| `BlobStream` | `BlobStream` | Access to #Blob heap | No |
| `GuidStream` | `GuidStream` | Access to #GUID heap | No |
| `USStream` | `USStream` | Access to #US (user strings) heap | No |
| `Types` | `IList<TypeDef>` | Non-nested types in the module | Yes |
| `Assembly` | `AssemblyDef` | The containing assembly (if any) | No |
| `Resources` | `ResourceCollection` | Managed resources | Yes |
| `ExportedTypes` | `IList<ExportedType>` | Type forwarders | Yes |

**Sources:** [src/DotNet/ModuleDefMD.cs:79-104](), [src/DotNet/ModuleDef.cs:186-329]()

### Resolving by RID or Token

`ModuleDefMD` provides `Resolve*` methods to get metadata objects by their row ID (RID) or metadata token:

```mermaid
graph LR
    Token["MDToken or RID"]
    Resolve["ResolveToken(token)<br/>or Resolve*(rid)"]
    
    Token --> Resolve
    
    Resolve --> TD["ResolveTypeDef(rid)<br/>→ TypeDef"]
    Resolve --> MD["ResolveMethod(rid)<br/>→ MethodDef"]
    Resolve --> FD["ResolveField(rid)<br/>→ FieldDef"]
    Resolve --> TR["ResolveTypeRef(rid)<br/>→ TypeRef"]
    Resolve --> MR["ResolveMemberRef(rid)<br/>→ MemberRef"]
    Resolve --> TS["ResolveTypeSpec(rid)<br/>→ TypeSpec"]
    Resolve --> Others["... (15 more Resolve methods)"]
```

**Example Resolve Methods:**

| Method | Table | Returns |
|--------|-------|---------|
| `ResolveTypeDef(uint rid)` | TypeDef | `TypeDef` |
| `ResolveMethod(uint rid)` | Method | `MethodDef` |
| `ResolveField(uint rid)` | Field | `FieldDef` |
| `ResolveTypeRef(uint rid)` | TypeRef | `TypeRef` |
| `ResolveMemberRef(uint rid, GenericParamContext gpContext)` | MemberRef | `MemberRef` |
| `ResolveAssemblyRef(uint rid)` | AssemblyRef | `AssemblyRef` |

**Sources:** [src/DotNet/ModuleDefMD.cs:667-844]()

---

## Error Handling

### Common Exceptions

| Exception | When Thrown | Resolution |
|-----------|-------------|------------|
| `ArgumentNullException` | Input parameter is null | Provide valid input |
| `IOException` | File cannot be read or stream read fails | Check file exists and has read permissions |
| `BadImageFormatException` | Not a valid PE file or .NET metadata corrupted | Ensure file is a valid .NET assembly |
| `BadImageFormatException` | `AssemblyDef.Load()` called on netmodule | Use `ModuleDefMD.Load()` instead |

### Validating Loaded Modules

After loading, check key properties:

```csharp
// Check if it's an assembly (has Assembly table)
if (module.Assembly == null) {
    // It's a netmodule, not an assembly
}

// Check if PDB loaded successfully
if (module.PdbState != null) {
    // PDB is available
}

// Check for types
if (module.Types.Count > 0) {
    // Has types
}
```

**Sources:** [src/DotNet/AssemblyDef.cs:370-501](), [src/DotNet/ModuleDef.cs:509-512]()

---

## Examples Summary

### Loading from File

```csharp
// Simple load
var module = ModuleDefMD.Load("Assembly.dll");

// With options
var options = new ModuleCreationOptions {
    Context = new ModuleContext(),
    TryToLoadPdbFromDisk = true
};
var module = ModuleDefMD.Load("Assembly.dll", options);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:144-152]()

### Loading from Byte Array

```csharp
byte[] data = File.ReadAllBytes("Assembly.dll");
var module = ModuleDefMD.Load(data);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:160-168]()

### Loading from Memory Address

```csharp
IntPtr addr = /* address of loaded assembly in memory */;
var module = ModuleDefMD.Load(addr);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:243-259]()

### Loading with PDB

```csharp
var options = new ModuleCreationOptions {
    PdbFileOrData = "Assembly.pdb"  // or byte[], or DataReaderFactory
};
var module = ModuleDefMD.Load("Assembly.dll", options);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:384-410]()

---

## Resource Management

`ModuleDefMD` implements `IDisposable`. When done with a module, call `Dispose()` to release resources:

```csharp
using (var module = ModuleDefMD.Load("Assembly.dll")) {
    // Use module
}
// or
var module = ModuleDefMD.Load("Assembly.dll");
try {
    // Use module
} finally {
    module.Dispose();
}
```

This disposes:
- The underlying `MetadataBase` object
- Any open file handles
- PDB resources

**Sources:** [src/DotNet/ModuleDefMD.cs:654-664](), [src/DotNet/ModuleDef.cs:854-873]()

---

## Next Steps

For more detailed information:
- [Loading Modules and Assemblies](#3.1) - Complete reference for all load methods and options
- [Lazy Loading and Performance](#3.2) - How dnlib optimizes memory and speed through lazy initialization
- [Metadata Tables and Streams](#3.3) - Understanding the low-level metadata structure

For information about working with loaded types and members:
- [Type and Member Definitions](#4) - Working with `TypeDef`, `MethodDef`, `FieldDef`, etc.
- [Type System](#5) - Understanding type signatures and references
- [Resolution and Import System](#6) - Resolving references and importing types

---

