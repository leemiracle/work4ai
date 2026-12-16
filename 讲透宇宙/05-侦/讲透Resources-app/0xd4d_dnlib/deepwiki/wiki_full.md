# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Examples/Examples.csproj](Examples/Examples.csproj)
- [README.md](README.md)
- [build.ps1](build.ps1)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/dnlib.csproj](src/dnlib.csproj)

</details>



This document provides a high-level introduction to dnlib, explaining what it is, its core capabilities, and the overall architecture of the library. It serves as an entry point for understanding the codebase structure.

For detailed information about specific subsystems, see:
- Loading assemblies: [Getting Started](#2), [Reading Assemblies](#3)
- Type system details: [Type System](#5)
- Writing assemblies: [Writing Assemblies](#7)
- Advanced features: [Advanced Topics](#8)

---

## What is dnlib?

dnlib is a .NET library for reading, modifying, and writing .NET assemblies and modules. It provides comprehensive access to PE file structure, metadata tables, type systems, method bodies (CIL instructions), debugging information (PDB files), and resources.

**Sources:** [README.md:1-3](), [src/dnlib.csproj:14-15]()

---

## Core Capabilities

dnlib supports the following major operations:

| Capability | Key Classes | Description |
|------------|-------------|-------------|
| **Reading Assemblies** | `ModuleDefMD`, `AssemblyDef` | Load .NET modules and assemblies from files, streams, byte arrays, or memory addresses |
| **Metadata Inspection** | `TypeDef`, `MethodDef`, `FieldDef`, `PropertyDef`, `EventDef` | Access all metadata definitions including types, methods, fields, properties, events, and custom attributes |
| **Type System** | `TypeSig`, `TypeRef`, `TypeSpec` | Work with type signatures, references, and generic instantiations |
| **Resolution** | `AssemblyResolver`, `Resolver` | Resolve type and member references across assemblies, including GAC and framework searches |
| **Import/Export** | `Importer` | Import types from `System.Reflection` or other modules; export managed methods (DllExport) |
| **Comparison** | `SigComparer` | Compare types, methods, fields semantically across different representations |
| **Method Bodies** | `CilBody`, `Instruction` | Read and modify CIL instructions, locals, exception handlers |
| **Writing Assemblies** | `ModuleWriter`, `NativeModuleWriter` | Generate PE files with proper headers, metadata tables, and strong name signing |
| **PDB Support** | `PdbReader`, `PdbWriter` | Read and write Windows PDB, Portable PDB, and Embedded Portable PDB files |
| **Resources** | `Resource`, `EmbeddedResource` | Manage .NET resources and Win32 resources |

**Sources:** [README.md:5-490](), [src/dnlib.csproj:14-15]()

---

## High-Level Architecture

The following diagram shows the overall system architecture and how the major components interact:

```mermaid
graph TB
    subgraph Input["Input Sources"]
        PEFile["PE File<br/>(.dll/.exe)"]
        PDBFile["PDB File"]
        ByteArray["Byte Array / Stream"]
        Memory["Memory (HINSTANCE)"]
    end
    
    subgraph ReadPipeline["Read Pipeline"]
        ModuleDefMD["ModuleDefMD"]
        TablesStream["TablesStream<br/>(64 metadata tables)"]
        Heaps["#Strings, #Blob,<br/>#GUID, #US Heaps"]
    end
    
    subgraph ObjectModel["In-Memory Object Model"]
        AssemblyDef["AssemblyDef"]
        TypeDef["TypeDef"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
        TypeSig["TypeSig Hierarchy"]
        Resources["Resources"]
    end
    
    subgraph ResolutionSystem["Resolution & Import"]
        ModuleContext["ModuleContext"]
        AssemblyResolver["AssemblyResolver"]
        Resolver["Resolver"]
        Importer["Importer"]
        SigComparer["SigComparer"]
    end
    
    subgraph WritePipeline["Write Pipeline"]
        ModuleWriter["ModuleWriter /<br/>NativeModuleWriter"]
        Metadata["Metadata"]
        PEHeaders["PE Headers"]
    end
    
    subgraph Output["Output"]
        OutputPE["PE File"]
        OutputPDB["PDB File"]
    end
    
    PEFile --> ModuleDefMD
    PDBFile --> ModuleDefMD
    ByteArray --> ModuleDefMD
    Memory --> ModuleDefMD
    
    ModuleDefMD --> TablesStream
    ModuleDefMD --> Heaps
    TablesStream --> TypeDef
    Heaps --> TypeDef
    
    ModuleDefMD --> AssemblyDef
    AssemblyDef --> TypeDef
    TypeDef --> MethodDef
    TypeDef --> FieldDef
    TypeDef --> TypeSig
    ModuleDefMD --> Resources
    
    ModuleDefMD --> ModuleContext
    ModuleContext --> AssemblyResolver
    AssemblyResolver --> Resolver
    Importer --> Resolver
    SigComparer --> Resolver
    
    TypeDef --> ModuleWriter
    MethodDef --> ModuleWriter
    TypeSig --> Metadata
    ModuleWriter --> Metadata
    ModuleWriter --> PEHeaders
    
    Metadata --> OutputPE
    PEHeaders --> OutputPE
    ModuleWriter --> OutputPDB
```

**Sources:** [README.md:5-50](), [src/DotNet/ModuleCreationOptions.cs:1-96]()

---

## The Three Major Pipelines

dnlib's functionality is organized into three major operational pipelines:

### 1. Read Pipeline

The read pipeline loads PE files and lazily constructs the in-memory object model:

- **Entry Point:** `ModuleDefMD.Load()` methods
- **Low-Level Access:** `TablesStream` reads 64 metadata tables from PE file
- **Heaps:** String, Blob, GUID, and User String heaps provide actual data
- **Lazy Loading:** Types, methods, and fields are created on-demand for performance
- **PDB Integration:** Optional PDB file loading for sequence points and local variable names

**Sources:** [README.md:15-50](), [src/DotNet/ModuleCreationOptions.cs:10-79]()

### 2. In-Memory Manipulation

Once loaded, the object model can be inspected and modified:

- **Metadata Definitions:** `TypeDef`, `MethodDef`, `FieldDef`, `PropertyDef`, `EventDef`
- **Type System:** `TypeSig` hierarchy represents all type signatures
- **References:** `TypeRef`, `MemberRef`, `MethodSpec` reference external types/members
- **Resolution:** Convert references to definitions using `AssemblyResolver`
- **Comparison:** Use `SigComparer` to compare types and members semantically
- **Import:** Use `Importer` to create references from `System.Reflection` types

**Sources:** [README.md:229-455](), [src/DotNet/CallingConventionSig.cs:1-1019]()

### 3. Write Pipeline

The write pipeline generates PE files from the modified object model:

- **Entry Points:** `module.Write()` for managed, `module.NativeWrite()` for C++/CLI
- **Module Writer:** `ModuleWriter` or `NativeModuleWriter` orchestrate the process
- **Metadata Serialization:** `Metadata` class rebuilds metadata tables and heaps
- **PE Generation:** Creates proper PE headers, sections, and import tables
- **Signing:** Optional strong name signing and PE checksum calculation
- **PDB Writing:** Optional PDB file generation (Windows or Portable PDB)

**Sources:** [README.md:54-98](), [src/dnlib.csproj:38-42]()

---

## Key Subsystems

The following diagram shows the major subsystems and their relationships:

```mermaid
graph LR
    subgraph Parsing["1. Parsing & Loading"]
        PE["PE File Parser<br/>(IPEImage)"]
        Tables["TablesStream"]
        ModMD["ModuleDefMD"]
    end
    
    subgraph Definitions["2. Metadata Definitions"]
        TD["TypeDef"]
        MD["MethodDef"]
        FD["FieldDef"]
        PD["PropertyDef"]
        ED["EventDef"]
    end
    
    subgraph TypeSys["3. Type System"]
        TS["TypeSig"]
        TR["TypeRef"]
        TSp["TypeSpec"]
        MS["MethodSpec"]
    end
    
    subgraph Resolution["4. Resolution"]
        AR["AssemblyResolver"]
        RES["Resolver"]
        CTX["ModuleContext"]
    end
    
    subgraph Comparison["5. Comparison & Import"]
        SC["SigComparer"]
        IMP["Importer"]
    end
    
    subgraph Writing["6. Writing"]
        MW["ModuleWriter"]
        MET["Metadata"]
        PEHDR["PEHeaders"]
    end
    
    PE --> ModMD
    Tables --> ModMD
    ModMD --> TD
    
    TD --> MD
    TD --> FD
    TD --> PD
    TD --> ED
    
    TD --> TS
    MD --> TS
    FD --> TS
    
    TR --> RES
    TSp --> RES
    AR --> RES
    CTX --> AR
    
    TD --> SC
    TS --> SC
    
    IMP --> TR
    IMP --> TS
    
    TD --> MW
    TS --> MET
    MW --> MET
    MW --> PEHDR
```

**Sources:** Derived from high-level architecture diagrams provided in context

---

## Code Entry Points

### Loading a Module

The primary entry point for reading assemblies is the `ModuleDefMD` class:

```csharp
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.exe", modCtx);
AssemblyDef asm = module.Assembly;
```

**Key Classes:**
- `ModuleDefMD` - Concrete implementation of module loaded from metadata
- `ModuleDef` - Abstract base class for all modules
- `ModuleContext` - Shared context for assembly resolution
- `AssemblyDef` - Assembly metadata container

**Sources:** [README.md:15-50]()

### Inspecting Types and Members

```csharp
// Iterate through types
foreach (TypeDef type in module.Types) {
    Console.WriteLine($"Type: {type.FullName}");
    
    // Iterate through methods
    foreach (MethodDef method in type.Methods) {
        Console.WriteLine($"  Method: {method.Name}");
        
        // Access method body
        if (method.HasBody) {
            CilBody body = method.Body;
            foreach (Instruction instr in body.Instructions) {
                Console.WriteLine($"    {instr}");
            }
        }
    }
}
```

**Key Classes:**
- `TypeDef` - Type definition
- `MethodDef` - Method definition
- `FieldDef` - Field definition
- `CilBody` - Method body with CIL instructions
- `Instruction` - Single CIL instruction

**Sources:** [README.md:229-336](), [src/DotNet/Emit/Instruction.cs:1-828]()

### Resolution and Import

```csharp
// Create resolver
ModuleContext modCtx = ModuleDef.CreateModuleContext();
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;

// Resolve a TypeRef to TypeDef
TypeDef resolvedType = someTypeRef.Resolve();

// Import from System.Reflection
Importer importer = new Importer(module);
ITypeDefOrRef consoleRef = importer.Import(typeof(System.Console));
```

**Key Classes:**
- `AssemblyResolver` - Finds assemblies in GAC or on disk
- `Resolver` - Resolves type and member references
- `Importer` - Imports from `System.Reflection` or other modules
- `SigComparer` - Compares signatures semantically

**Sources:** [README.md:398-454]()

### Writing a Module

```csharp
// Simple write
module.Write(@"C:\output.dll");

// Write with options
var opts = new ModuleWriterOptions(module);
opts.WritePdb = true;
opts.InitializeStrongNameSigning(module, new StrongNameKey(@"key.snk"));
module.Write(@"C:\output.dll", opts);

// Write C++/CLI assembly
module.NativeWrite(@"C:\output.dll");
```

**Key Classes:**
- `ModuleWriter` - Writes managed assemblies
- `NativeModuleWriter` - Writes C++/CLI (mixed-mode) assemblies
- `ModuleWriterOptions` - Configuration for writing
- `Metadata` - Serializes metadata tables

**Sources:** [README.md:54-135]()

---

## Project Structure

dnlib is organized as follows:

| Component | Description |
|-----------|-------------|
| **`src/dnlib.csproj`** | Main project file targeting multiple frameworks (net35, net45, netstandard2.0, net6.0) |
| **`src/DotNet/`** | High-level API: `ModuleDef`, `TypeDef`, `MethodDef`, type system |
| **`src/DotNet/MD/`** | Low-level metadata access: `TablesStream`, metadata tables |
| **`src/DotNet/Emit/`** | CIL instruction classes: `Instruction`, `OpCode` |
| **`src/DotNet/Writer/`** | Module writing: `ModuleWriter`, `Metadata`, PE generation |
| **`src/DotNet/Pdb/`** | PDB support: reading and writing debugging information |
| **`src/PE/`** | PE file parsing: headers, sections, imports |
| **`Examples/`** | Example code demonstrating usage |
| **`.github/workflows/`** | CI/CD pipeline for automated building and NuGet publishing |

**Sources:** [src/dnlib.csproj:1-71](), [.github/workflows/build.yml:1-79]()

---

## Thread Safety

dnlib can optionally be built with thread-safe collections by defining the `THREAD_SAFE` preprocessor symbol. By default, dnlib uses non-thread-safe collections for better performance. When thread safety is enabled, the assembly name includes "(thread safe)" to distinguish it.

**Sources:** [src/dnlib.csproj:7,18]()

---

## Target Frameworks

dnlib supports multiple .NET frameworks to maximize compatibility:

- **net35** - .NET Framework 3.5 (Windows only, requires MSBuild)
- **net45** - .NET Framework 4.5
- **netstandard2.0** - .NET Standard 2.0 (cross-platform)
- **net6.0** - .NET 6.0 and later

The net35 target cannot be built with `dotnet build` and requires MSBuild on Windows.

**Sources:** [src/dnlib.csproj:8-12](), [build.ps1:1-37]()

---

## Build and Distribution

dnlib is distributed as a NuGet package:

- **Package ID:** `dnlib`
- **License:** MIT
- **Repository:** https://github.com/0xd4d/dnlib
- **Build Script:** `build.ps1` uses MSBuild on Windows, `dotnet` on other platforms
- **CI/CD:** GitHub Actions builds on Windows and Ubuntu, publishes to nuget.org on releases

**Sources:** [src/dnlib.csproj:20-28](), [.github/workflows/build.yml:1-79](), [build.ps1:1-37]()

---

## Next Steps

To learn more about specific aspects of dnlib:

- **Getting started with basic usage:** See [Getting Started](#2)
- **Loading modules with various options:** See [Loading Modules and Assemblies](#3.1)
- **Understanding the type system:** See [Type System](#5)
- **Resolving cross-assembly references:** See [Resolution and Import System](#6)
- **Writing modified assemblies:** See [Writing Assemblies](#7)
- **Working with PDB files, resources, or IL instructions:** See [Advanced Topics](#8)
- **Building from source or contributing:** See [Build and Development](#9)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)

</details>



This page provides a quick start guide for using dnlib to load and inspect .NET assemblies. It covers installation via NuGet, basic loading operations, and essential concepts for working with the library. For detailed information about the read pipeline and lazy loading mechanisms, see [Reading Assemblies](#3). For information about modifying and writing assemblies, see [Writing Assemblies](#7).

---

## Installation

dnlib is distributed as a NuGet package. Add it to your project using:

```
Install-Package dnlib
```

Or via the .NET CLI:

```
dotnet add package dnlib
```

The library targets multiple frameworks: `net35`, `net45`, `net6.0`, and `netstandard2.0`, ensuring broad compatibility.

**Sources:** [README.md:1-2]()

---

## Required Namespaces

Import the following namespaces in your code:

```csharp
using dnlib.DotNet;
using dnlib.DotNet.Emit;  // Only needed for reading/writing method bodies
```

The `dnlib.DotNet` namespace contains all core types for working with modules, assemblies, and metadata. The `dnlib.DotNet.Emit` namespace provides CIL instruction types.

**Sources:** [README.md:8-13]()

---

## Core Classes Overview

The following table maps dnlib's primary classes to their purposes:

| Class | Purpose | When to Use |
|-------|---------|-------------|
| `ModuleDefMD` | Module loaded from metadata | When reading existing .NET files |
| `ModuleDef` | Abstract module base class | Base type for all modules |
| `AssemblyDef` | Assembly definition | When working with multi-module assemblies |
| `TypeDef` | Type definition | Represents an actual type defined in the module |
| `MethodDef` | Method definition | Represents a method with optional CIL body |
| `FieldDef` | Field definition | Represents a field in a type |
| `ModuleContext` | Resolution context | Enables resolving types across assemblies |

**Sources:** [src/DotNet/ModuleDefMD.cs:26-27](), [src/DotNet/ModuleDef.cs:21](), [src/DotNet/AssemblyDef.cs:19]()

---

## Module Loading Pipeline

The following diagram shows the high-level flow from a PE file on disk to an in-memory object model:

```mermaid
graph TB
    PEFile["PE File on Disk<br/>.exe or .dll"]
    LoadMethods["ModuleDefMD.Load()<br/>methods"]
    ModuleDefMD["ModuleDefMD<br/>instance"]
    ModuleContext["ModuleContext<br/>(optional)"]
    TypeDef["TypeDef collection<br/>module.Types"]
    
    PEFile --> LoadMethods
    ModuleContext -.provides resolver.-> LoadMethods
    LoadMethods --> ModuleDefMD
    ModuleDefMD --> TypeDef
    
    LoadMethods --> |from file| LoadFile["Load(string fileName)"]
    LoadMethods --> |from bytes| LoadBytes["Load(byte[] data)"]
    LoadMethods --> |from memory| LoadMemory["Load(IntPtr addr)"]
    LoadMethods --> |from stream| LoadStream["Load(Stream stream)"]
```

**Diagram: Module Loading Entry Points**

This diagram shows how different data sources (files, bytes, memory, streams) all flow through `ModuleDefMD.Load()` methods to create a `ModuleDefMD` instance. The `ModuleContext` parameter is optional but recommended for enabling type resolution.

**Sources:** [src/DotNet/ModuleDefMD.cs:138-342]()

---

## Loading a Module from a File

The most common operation is loading a module from a file. The following example demonstrates the recommended pattern:

```csharp
// Create a module context for assembly resolution
ModuleContext modCtx = ModuleDef.CreateModuleContext();

// Load the module
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.exe", modCtx);

// Access the assembly (if this is an assembly, not just a module)
AssemblyDef asm = module.Assembly;
Console.WriteLine("Assembly: {0}", asm);
```

The `ModuleContext` parameter enables the module to resolve references to types in other assemblies. Without it, calls to `TypeRef.Resolve()` or `MemberRef.Resolve()` will fail.

**Important:** For .NET Core assemblies, configure the context to disable GAC loading:

```csharp
ModuleContext modCtx = ModuleDef.CreateModuleContext();
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;
asmResolver.EnableTypeDefCache = true;  // Optional: enables fast type lookups
```

**Sources:** [README.md:17-33](), [src/DotNet/ModuleDefMD.cs:138-153](), [src/DotNet/ModuleDef.cs:402-427]()

---

## Alternative Loading Methods

`ModuleDefMD` provides static `Load()` methods for various data sources:

| Method Signature | Use Case | Example |
|-----------------|----------|---------|
| `Load(string fileName, ModuleContext)` | Load from file path | Disk-based assemblies |
| `Load(byte[] data, ModuleContext)` | Load from byte array | In-memory assemblies |
| `Load(IntPtr addr, ModuleContext)` | Load from memory address | Injected or mapped assemblies |
| `Load(Stream stream, ModuleContext)` | Load from stream | Network or embedded resources |
| `Load(System.Reflection.Module, ModuleContext)` | Load from reflection | Interop with System.Reflection |

### Loading from Byte Array

```csharp
byte[] data = System.IO.File.ReadAllBytes(@"C:\path\to\file.dll");
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(data, modCtx);
```

### Loading from Memory Address

```csharp
IntPtr addr = ...; // Address of loaded module in memory
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(addr, modCtx);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:138-342](), [README.md:27-43]()

---

## Module Creation Options

For advanced scenarios, use `ModuleCreationOptions` to configure module loading:

```csharp
var options = new ModuleCreationOptions(modCtx);

// Load PDB file from disk or embedded
options.TryToLoadPdbFromDisk = true;

// Or specify PDB file/data explicitly
options.PdbFileOrData = @"C:\path\to\file.pdb";  // or byte[] or DataReaderFactory

// For obfuscated Mono/Unity assemblies
options.Runtime = CLRRuntimeReaderKind.Mono;

ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.dll", options);
```

The `ModuleCreationOptions` class provides control over:
- PDB file loading behavior
- Custom corlib assembly reference
- Runtime reader kind (CLR vs Mono)

**Sources:** [src/DotNet/ModuleCreationOptions.cs:10-79](), [src/DotNet/ModuleDefMD.cs:358-382]()

---

## Inspecting Loaded Modules

Once a module is loaded, you can access its contents through strongly-typed properties:

```csharp
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.dll", modCtx);

// Get module name
Console.WriteLine("Module: {0}", module.Name);

// Get all non-nested types (lazy loaded)
foreach (TypeDef type in module.Types) {
    Console.WriteLine("Type: {0}", type.FullName);
}

// Get all types including nested types
foreach (TypeDef type in module.GetTypes()) {
    Console.WriteLine("Type: {0}", type.FullName);
}

// Access the global <Module> type
TypeDef globalType = module.GlobalType;

// Access resources
foreach (Resource resource in module.Resources) {
    Console.WriteLine("Resource: {0}", resource.Name);
}
```

**Key Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `UTF8String` | Module name (e.g., "MyApp.dll") |
| `Types` | `IList<TypeDef>` | Non-nested types only (lazy loaded) |
| `Assembly` | `AssemblyDef` | Parent assembly (null for netmodules) |
| `Resources` | `ResourceCollection` | Embedded resources |
| `Location` | `string` | File path if loaded from disk |
| `Kind` | `ModuleKind` | Console, Windows, Dll, or NetModule |
| `RuntimeVersion` | `string` | CLR version string from metadata |

**Sources:** [src/DotNet/ModuleDef.cs:86-513](), [README.md:45-50]()

---

## Type System Basics

The following diagram maps natural language concepts to dnlib's type system classes:

```mermaid
graph LR
    subgraph "What You Want"
        IntType["Integer Type"]
        StringType["String Type"]
        ListType["Generic List"]
        ArrayType["Array Type"]
        CustomType["Your Custom Class"]
    end
    
    subgraph "dnlib Classes"
        CorLibTypeSig["CorLibTypeSig<br/>module.CorLibTypes.Int32"]
        StringSig["CorLibTypeSig<br/>module.CorLibTypes.String"]
        GenericInstSig["GenericInstSig<br/>List&lt;T&gt;"]
        SZArraySig["SZArraySig<br/>T[]"]
        TypeDef["TypeDef<br/>module.Types"]
    end
    
    IntType --> CorLibTypeSig
    StringType --> StringSig
    ListType --> GenericInstSig
    ArrayType --> SZArraySig
    CustomType --> TypeDef
```

**Diagram: Natural Language to Type System Mapping**

Understanding the distinction between type definitions and type signatures is crucial:

- **`TypeDef`**: An actual type defined in a module (like a class you wrote)
- **`TypeRef`**: A reference to a type (possibly in another assembly)
- **`TypeSpec`**: A generic instantiation or array type specification
- **`TypeSig`**: A type signature used in method signatures and locals

```mermaid
graph TB
    Module["ModuleDefMD"]
    Types["module.Types<br/>(IList&lt;TypeDef&gt;)"]
    TypeDef["TypeDef<br/>A type definition"]
    Methods["typeDef.Methods<br/>(IList&lt;MethodDef&gt;)"]
    Fields["typeDef.Fields<br/>(IList&lt;FieldDef&gt;)"]
    MethodDef["MethodDef<br/>A method"]
    MethodSig["methodDef.MethodSig<br/>(MethodSig)"]
    RetType["methodSig.RetType<br/>(TypeSig)"]
    Params["methodSig.Params<br/>(IList&lt;TypeSig&gt;)"]
    
    Module --> Types
    Types --> TypeDef
    TypeDef --> Methods
    TypeDef --> Fields
    Methods --> MethodDef
    MethodDef --> MethodSig
    MethodSig --> RetType
    MethodSig --> Params
```

**Diagram: Module Object Model Navigation**

**Sources:** [README.md:229-295](), [src/DotNet/ModuleDef.cs:188-200]()

---

## Module Context and Assembly Resolution

When loading modules, providing a `ModuleContext` enables resolution of type and member references across assemblies:

```csharp
// Create a shared context for all modules
ModuleContext modCtx = ModuleDef.CreateModuleContext();

// Load primary module
ModuleDefMD module = ModuleDefMD.Load(@"C:\myapp.dll", modCtx);

// Enable type cache for better performance (optional)
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;
asmResolver.EnableTypeDefCache = true;

// Now type resolution works
TypeRef typeRef = ...; // some type reference
TypeDef typeDef = typeRef.Resolve();  // Resolves to actual type definition
```

**Important:** All manually loaded modules should be added to the resolver cache:

```csharp
ModuleDefMD mod1 = ModuleDefMD.Load(@"C:\lib1.dll", modCtx);
ModuleDefMD mod2 = ModuleDefMD.Load(@"C:\lib2.dll", modCtx);

// Add to cache so they can resolve each other's types
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;
asmResolver.AddToCache(mod1);
asmResolver.AddToCache(mod2);
```

The `ModuleContext` contains:
- **`AssemblyResolver`**: Locates assemblies by name (searches GAC, disk paths, cache)
- **`Resolver`**: Resolves `TypeRef` and `MemberRef` to their definitions

Without a properly configured `ModuleContext`, any attempt to resolve references will fail with a null return value.

**Sources:** [README.md:398-424](), [src/DotNet/ModuleDef.cs:402-427]()

---

## Accessing Core Library Types

Every module has a `CorLibTypes` property providing quick access to common primitive types:

```csharp
ModuleDefMD module = ...;
ICorLibTypes corLib = module.CorLibTypes;

// Access primitive type signatures
TypeSig int32Sig = corLib.Int32;
TypeSig stringSig = corLib.String;
TypeSig objectSig = corLib.Object;
TypeSig voidSig = corLib.Void;

// For types not in CorLibTypes, create a TypeRef
TypeRef consoleRef = new TypeRefUser(
    module,
    "System",
    "Console",
    module.CorLibTypes.AssemblyRef
);
```

The `CorLibTypes` property returns type signatures for:
- Integer types (`Byte`, `Int16`, `Int32`, `Int64`, `UInt32`, etc.)
- Floating point types (`Single`, `Double`)
- `Boolean`, `Char`, `String`, `Object`, `Void`
- `IntPtr`, `UIntPtr`, `TypedReference`

**Sources:** [README.md:431-438](), [src/DotNet/ModuleDef.cs:403-405]()

---

## Loading Assemblies

To load an entire assembly (not just a module), use `AssemblyDef.Load()`:

```csharp
ModuleContext modCtx = ModuleDef.CreateModuleContext();
AssemblyDef asm = AssemblyDef.Load(@"C:\path\to\file.dll", modCtx);

// Access the manifest module
ModuleDef manifestModule = asm.ManifestModule;

// Access all modules in a multi-module assembly
foreach (ModuleDef module in asm.Modules) {
    Console.WriteLine("Module: {0}", module.Name);
}

// Find types across all modules
TypeDef type = asm.Find("MyNamespace.MyType", isReflectionName: false);
```

If the file is a netmodule (a module without an assembly manifest), `AssemblyDef.Load()` will throw a `BadImageFormatException`. In that case, use `ModuleDefMD.Load()` instead.

**Sources:** [src/DotNet/AssemblyDef.cs:352-501](), [README.md:45-50]()

---

## PDB File Loading

dnlib automatically loads PDB files when available. The default behavior can be customized:

```csharp
var options = new ModuleCreationOptions(modCtx);

// Load PDB from disk (default: true)
options.TryToLoadPdbFromDisk = true;

// Or specify PDB explicitly
options.PdbFileOrData = @"C:\path\to\file.pdb";  // string path
// or
options.PdbFileOrData = pdbBytes;  // byte[]
// or
options.PdbFileOrData = pdbDataReaderFactory;  // DataReaderFactory

ModuleDefMD module = ModuleDefMD.Load(@"C:\file.dll", options);

// Check if PDB was loaded
PdbState pdbState = module.PdbState;
if (pdbState != null) {
    Console.WriteLine("PDB loaded successfully");
}
```

dnlib supports:
- **Windows PDB** (readable on all platforms, writable only on Windows)
- **Portable PDB** (cross-platform)
- **Embedded Portable PDB** (stored in PE file)

**Sources:** [README.md:82-100](), [src/DotNet/ModuleDefMD.cs:384-483](), [src/DotNet/ModuleCreationOptions.cs:25-37]()

---

## Disposing Modules

Modules implement `IDisposable` and should be disposed when no longer needed:

```csharp
using (var module = ModuleDefMD.Load(@"C:\file.dll", modCtx)) {
    // Work with module
    foreach (var type in module.Types) {
        Console.WriteLine(type.FullName);
    }
} // Module automatically disposed here
```

Disposing a module:
- Disposes the PDB file reader (if loaded)
- Disposes the type cache (if enabled)
- Releases underlying metadata resources

**Sources:** [src/DotNet/ModuleDef.cs:854-873]()

---

## Common Patterns Summary

The following table summarizes common getting-started patterns:

| Task | Code Pattern |
|------|--------------|
| Load module with resolution | `ModuleDefMD.Load(path, ModuleDef.CreateModuleContext())` |
| Load assembly | `AssemblyDef.Load(path, modCtx)` |
| Load with PDB | Use `ModuleCreationOptions` with `TryToLoadPdbFromDisk = true` |
| Access types | `module.Types` (non-nested) or `module.GetTypes()` (all) |
| Find specific type | `module.Find("Namespace.Type", false)` |
| Access primitive types | `module.CorLibTypes.Int32` |
| Enable fast type lookups | `modCtx.AssemblyResolver.EnableTypeDefCache = true` |

---

## Next Steps

After loading and inspecting modules, explore:

- **[Reading Assemblies](#3)**: Deep dive into the lazy loading pipeline, metadata streams, and performance optimization
- **[Type and Member Definitions](#4)**: Working with `TypeDef`, `MethodDef`, `FieldDef`, and their properties
- **[Type System](#5)**: Understanding type signatures, references, and the distinction between `TypeSig` and `ITypeDefOrRef`
- **[Resolution and Import System](#6)**: Advanced assembly resolution, signature comparison, and importing types from `System.Reflection`
- **[Writing Assemblies](#7)**: Modifying and saving assemblies back to disk

**Sources:** [README.md:1-490]()

---

# Page: Reading Assemblies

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

# Page: Loading Modules and Assemblies

# Loading Modules and Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)

</details>



## Purpose and Scope

This page documents how to load .NET modules and assemblies into dnlib's in-memory representation using `ModuleDefMD` and `AssemblyDef`. It covers the various `Load()` method overloads, configuration through `ModuleCreationOptions`, and the role of `ModuleContext` in resolution. For information about the metadata structures and lazy loading behavior, see [Lazy Loading and Performance](#3.2). For details about metadata tables and streams, see [Metadata Tables and Streams](#3.3).

---

## Loading Sources and Entry Points

dnlib provides multiple entry points for loading .NET modules and assemblies from various sources. The primary classes are `ModuleDefMD` (for loading modules) and `AssemblyDef` (for loading assemblies).

### Load Method Overloads

```mermaid
graph TB
    subgraph "Load Sources"
        FileSource["File Path (string)"]
        ByteSource["Byte Array (byte[])"]
        StreamSource["Stream"]
        MemorySource["Memory Address (IntPtr)"]
        ReflectionSource["Reflection Module"]
        PEImageSource["IPEImage"]
    end
    
    subgraph "Load Entry Points"
        ModuleLoad["ModuleDefMD.Load()"]
        AssemblyLoad["AssemblyDef.Load()"]
    end
    
    subgraph "Configuration"
        Options["ModuleCreationOptions"]
        Context["ModuleContext"]
        PdbOptions["PDB Loading Options"]
        Runtime["CLRRuntimeReaderKind"]
    end
    
    subgraph "Result"
        ModuleDef["ModuleDefMD instance"]
        AssemblyDef["AssemblyDef instance"]
    end
    
    FileSource --> ModuleLoad
    ByteSource --> ModuleLoad
    StreamSource --> ModuleLoad
    MemorySource --> ModuleLoad
    ReflectionSource --> ModuleLoad
    PEImageSource --> ModuleLoad
    
    FileSource --> AssemblyLoad
    ByteSource --> AssemblyLoad
    StreamSource --> AssemblyLoad
    MemorySource --> AssemblyLoad
    
    Options --> ModuleLoad
    Options --> AssemblyLoad
    Context --> Options
    PdbOptions --> Options
    Runtime --> Options
    
    ModuleLoad --> ModuleDef
    AssemblyLoad --> AssemblyDef
    AssemblyDef --> ModuleDef
```

**Sources:** [src/DotNet/ModuleDefMD.cs:138-342](), [src/DotNet/AssemblyDef.cs:352-501]()

---

## Loading Modules with ModuleDefMD

`ModuleDefMD` is the concrete class created when loading a .NET module from metadata. It provides static `Load()` methods for various input sources.

### Loading from File

The most common approach is loading a module from a file path:

```csharp
// Basic loading
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.exe");

// With ModuleContext for assembly resolution
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.exe", modCtx);

// With full options
ModuleCreationOptions options = new ModuleCreationOptions(modCtx);
options.TryToLoadPdbFromDisk = true;
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.exe", options);
```

The file-based load methods are defined at [src/DotNet/ModuleDefMD.cs:138-152](). They call `MetadataFactory.Load()` internally to parse the PE file structure.

**Sources:** [src/DotNet/ModuleDefMD.cs:138-152](), [README.md:17-25]()

### Loading from Byte Array

Loading from in-memory byte arrays is useful when the module data is already in memory:

```csharp
byte[] data = File.ReadAllBytes(@"C:\path\to\file.dll");
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(data, modCtx);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:154-168](), [README.md:28-34]()

### Loading from Stream

Stream-based loading reads all bytes from the stream. It is less efficient than file-based loading:

```csharp
using (Stream stream = File.OpenRead(@"C:\path\to\file.dll"))
{
    ModuleDefMD module = ModuleDefMD.Load(stream, modCtx);
}
```

The stream load implementation at [src/DotNet/ModuleDefMD.cs:304-342]() reads the entire stream into a byte array and delegates to `Load(byte[], ModuleCreationOptions)`.

**Sources:** [src/DotNet/ModuleDefMD.cs:304-342]()

### Loading from Memory Address

dnlib can load modules directly from memory using a base address pointer. This is useful for analyzing loaded modules in a process:

```csharp
IntPtr moduleBase = ...; // Base address of loaded module
ModuleDefMD module = ModuleDefMD.Load(moduleBase, modCtx);

// With image layout specification
ModuleDefMD module = ModuleDefMD.Load(moduleBase, modCtx, ImageLayout.Memory);
```

The memory-based load methods support both file layout and memory layout through the `ImageLayout` parameter at [src/DotNet/ModuleDefMD.cs:286-300]().

**Sources:** [src/DotNet/ModuleDefMD.cs:238-300]()

### Loading from Reflection Module

dnlib can load from `System.Reflection.Module` instances:

```csharp
System.Reflection.Module reflectionModule = typeof(void).Module; // mscorlib
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(reflectionModule, modCtx);
```

The reflection module loader at [src/DotNet/ModuleDefMD.cs:170-236]() attempts to obtain the module's HINSTANCE using `Marshal.GetHINSTANCE()` and loads from memory. If unsuccessful, it falls back to loading from the module's file path.

**Sources:** [src/DotNet/ModuleDefMD.cs:170-236](), [README.md:36-43]()

### Loading from IPEImage

For advanced scenarios, you can load from a pre-parsed PE image:

```csharp
IPEImage peImage = ...; // Obtained from PE parsing
ModuleDefMD module = ModuleDefMD.Load(peImage, modCtx);
```

**Sources:** [src/DotNet/ModuleDefMD.cs:262-282]()

---

## Loading Assemblies with AssemblyDef

`AssemblyDef.Load()` methods load assemblies (which contain modules). The manifest module is accessible via the `ManifestModule` property. These methods internally use `ModuleDefMD.Load()` and verify that an assembly table exists.

### Assembly Load Methods

```csharp
// From file
AssemblyDef assembly = AssemblyDef.Load(@"C:\path\to\assembly.dll", modCtx);

// From byte array
byte[] data = File.ReadAllBytes(@"C:\path\to\assembly.dll");
AssemblyDef assembly = AssemblyDef.Load(data, modCtx);

// From memory address
IntPtr addr = ...;
AssemblyDef assembly = AssemblyDef.Load(addr, modCtx);

// From stream
using (Stream stream = File.OpenRead(@"C:\path\to\assembly.dll"))
{
    AssemblyDef assembly = AssemblyDef.Load(stream, modCtx);
}
```

All `AssemblyDef.Load()` methods throw `BadImageFormatException` if the file contains only a .NET module without an assembly manifest (i.e., no Assembly table row). In such cases, use `ModuleDefMD.Load()` instead.

**Sources:** [src/DotNet/AssemblyDef.cs:352-501](), [README.md:45-50]()

---

## Module Creation Options

`ModuleCreationOptions` configures how modules are loaded. It is passed to `Load()` methods to control various behaviors.

### ModuleCreationOptions Structure

```mermaid
graph LR
    subgraph "ModuleCreationOptions"
        Context["Context (ModuleContext)"]
        PdbOptions["PdbOptions (PdbReaderOptions)"]
        PdbFileOrData["PdbFileOrData (string/byte[]/DataReaderFactory)"]
        TryLoadPdb["TryToLoadPdbFromDisk (bool)"]
        CorLibRef["CorLibAssemblyRef (AssemblyRef)"]
        Runtime["Runtime (CLRRuntimeReaderKind)"]
    end
    
    subgraph "ModuleContext"
        AsmResolver["AssemblyResolver"]
        TypeResolver["Type Resolver"]
    end
    
    subgraph "CLRRuntimeReaderKind"
        CLR["CLR (Microsoft .NET)"]
        Mono["Mono (Unity/Mono)"]
    end
    
    Context --> AsmResolver
    Context --> TypeResolver
    Runtime --> CLR
    Runtime --> Mono
```

**Sources:** [src/DotNet/ModuleCreationOptions.cs:1-95]()

### Configuration Properties

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `Context` | `ModuleContext` | `null` | Module context containing assembly resolver and type resolver |
| `PdbOptions` | `PdbReaderOptions` | `None` | PDB reader configuration flags |
| `PdbFileOrData` | `object` | `null` | PDB file path (string), data (byte[]), or DataReaderFactory |
| `TryToLoadPdbFromDisk` | `bool` | `true` | Automatically load PDB from disk or embedded portable PDB |
| `CorLibAssemblyRef` | `AssemblyRef` | `null` | Override corlib assembly reference (use module's default if null) |
| `Runtime` | `CLRRuntimeReaderKind` | `CLR` | Runtime reader kind: CLR or Mono |

**Sources:** [src/DotNet/ModuleCreationOptions.cs:10-79]()

### Creating ModuleCreationOptions

```csharp
// Basic options with context
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleCreationOptions options = new ModuleCreationOptions(modCtx);

// Configure PDB loading
options.PdbFileOrData = @"C:\path\to\custom.pdb"; // Explicit PDB path
options.PdbOptions = PdbReaderOptions.None;

// Disable automatic PDB loading
options.TryToLoadPdbFromDisk = false;

// For obfuscated Unity/Mono assemblies
options.Runtime = CLRRuntimeReaderKind.Mono;

// Custom corlib reference
options.CorLibAssemblyRef = new AssemblyRefUser("System.Private.CoreLib", 
    new Version(6, 0, 0, 0), 
    new PublicKeyToken("7cec85d7bea7798e"));
```

**Sources:** [src/DotNet/ModuleCreationOptions.cs:54-78](), [README.md:52-53]()

---

## Module Context

`ModuleContext` provides shared state for assembly resolution and type resolution. It should be shared across all modules loaded in a session to enable efficient caching.

### ModuleContext Initialization

```mermaid
graph TB
    CreateContext["ModuleDef.CreateModuleContext()"]
    ModuleContext["ModuleContext instance"]
    AssemblyResolver["AssemblyResolver"]
    TypeDefCache["TypeDef Cache"]
    
    CreateContext --> ModuleContext
    ModuleContext --> AssemblyResolver
    AssemblyResolver --> TypeDefCache
    
    subgraph "Assembly Resolution"
        GAC["GAC Search"]
        PrePaths["Pre-search Paths"]
        PostPaths["Post-search Paths"]
        Cache["Assembly Cache"]
    end
    
    AssemblyResolver --> GAC
    AssemblyResolver --> PrePaths
    AssemblyResolver --> PostPaths
    AssemblyResolver --> Cache
```

**Sources:** [src/DotNet/ModuleDef.cs:402-427](), [README.md:404-424]()

### Using ModuleContext

```csharp
// Create and share a context
ModuleContext modCtx = ModuleDef.CreateModuleContext();
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;

// Enable TypeDef cache (only if assemblies are read-only)
asmResolver.EnableTypeDefCache = true;

// Load multiple modules with shared context
ModuleDefMD mod1 = ModuleDefMD.Load(@"C:\assembly1.dll", modCtx);
ModuleDefMD mod2 = ModuleDefMD.Load(@"C:\assembly2.dll", modCtx);

// Add to resolver cache
asmResolver.AddToCache(mod1);
asmResolver.AddToCache(mod2);

// Set context after loading
ModuleDefMD mod3 = ModuleDefMD.Load(@"C:\assembly3.dll");
mod3.Context = modCtx;
asmResolver.AddToCache(mod3);
```

The shared `ModuleContext` enables:
1. **Assembly caching** - Loaded assemblies are cached to avoid redundant disk I/O
2. **Type resolution** - Cross-assembly type references can be resolved
3. **Performance optimization** - TypeDef cache provides O(1) type lookup

**Sources:** [README.md:404-424](), [src/DotNet/ModuleDef.cs:417-427]()

---

## Runtime Kinds: CLR vs Mono

The `CLRRuntimeReaderKind` enum specifies which CLR runtime to target when reading metadata. This affects how certain obfuscated or non-standard metadata is interpreted.

### Runtime Kind Values

| Value | Description | Use Case |
|-------|-------------|----------|
| `CLR` | Microsoft's CLRs (.NET Framework, .NET Core) | Standard .NET assemblies |
| `Mono` | Mono's CLR (Mono, Unity) | Obfuscated Unity/Mono assemblies |

**Sources:** [src/DotNet/ModuleCreationOptions.cs:81-94]()

### Specifying Runtime Kind

```csharp
// For obfuscated Unity assemblies
ModuleCreationOptions options = new ModuleCreationOptions(CLRRuntimeReaderKind.Mono);
ModuleDefMD module = ModuleDefMD.Load(@"C:\Unity\Assembly-CSharp.dll", options);

// Or set the Runtime property
ModuleCreationOptions options = new ModuleCreationOptions();
options.Runtime = CLRRuntimeReaderKind.Mono;
ModuleDefMD module = ModuleDefMD.Load(@"C:\Unity\Assembly-CSharp.dll", options);
```

The runtime kind determines which `MetadataFactory` implementation is used internally. The Mono reader handles certain metadata variations that occur in obfuscated Mono assemblies.

**Sources:** [src/DotNet/ModuleCreationOptions.cs:45-78](), [README.md:52-53](), [src/DotNet/ModuleDefMD.cs:152]()

---

## PDB Loading

dnlib supports automatic and manual PDB loading for debugging information. PDB files provide source file information, sequence points, local variable names, and custom debug information.

### Automatic PDB Loading

By default, `ModuleCreationOptions.TryToLoadPdbFromDisk` is `true`, which automatically loads PDB files:

```csharp
ModuleContext modCtx = ModuleDef.CreateModuleContext();
ModuleDefMD module = ModuleDefMD.Load(@"C:\assembly.dll", modCtx);
// Automatically loads C:\assembly.pdb if it exists
// or embedded portable PDB if present in the PE file

if (module.PdbState != null)
{
    Console.WriteLine("PDB loaded successfully");
}
```

The PDB loading logic at [src/DotNet/ModuleDefMD.cs:384-410]() searches for:
1. Explicit PDB specified in `ModuleCreationOptions.PdbFileOrData`
2. PDB file on disk with same name as module (e.g., `assembly.pdb` for `assembly.dll`)
3. Embedded portable PDB in the PE file

**Sources:** [src/DotNet/ModuleDefMD.cs:384-410](), [src/DotNet/ModuleCreationOptions.cs:32-37]()

### Manual PDB Loading

You can specify a custom PDB location or disable automatic loading:

```csharp
// Specify custom PDB file path
ModuleCreationOptions options = new ModuleCreationOptions(modCtx);
options.PdbFileOrData = @"C:\custom\path\debug.pdb";
ModuleDefMD module = ModuleDefMD.Load(@"C:\assembly.dll", options);

// Load from byte array
byte[] pdbData = File.ReadAllBytes(@"C:\debug.pdb");
options.PdbFileOrData = pdbData;
ModuleDefMD module = ModuleDefMD.Load(@"C:\assembly.dll", options);

// Disable automatic loading
options.TryToLoadPdbFromDisk = false;
ModuleDefMD module = ModuleDefMD.Load(@"C:\assembly.dll", options);

// Load PDB after module creation
module.LoadPdb(@"C:\custom.pdb");
```

The `LoadPdb()` methods at [src/DotNet/ModuleDefMD.cs:413-483]() provide various overloads for post-creation PDB loading.

**Sources:** [src/DotNet/ModuleDefMD.cs:413-483](), [src/DotNet/ModuleCreationOptions.cs:20-37](), [README.md:82-100]()

---

## Module Initialization Pipeline

When a module is loaded, dnlib follows a multi-stage initialization pipeline that balances initial load speed with on-demand data access.

### Load Pipeline Stages

```mermaid
graph TB
    Input["Input Source (File/Memory/Bytes)"]
    MetadataFactory["MetadataFactory.Load()"]
    PEImage["IPEImage (PE Parser)"]
    Metadata["MetadataBase"]
    Streams["Metadata Streams"]
    
    Constructor["ModuleDefMD Constructor"]
    BasicInit["Initialize Basic Metadata"]
    TablesInit["Initialize Tables (SimpleLazyList)"]
    RidAlloc["Allocate RID Ranges"]
    FindCorLib["Find/Create CorLib AssemblyRef"]
    PdbInit["Initialize PDB (if enabled)"]
    Ready["ModuleDefMD Ready"]
    
    Input --> MetadataFactory
    MetadataFactory --> PEImage
    PEImage --> Metadata
    Metadata --> Streams
    
    Streams --> Constructor
    Constructor --> BasicInit
    BasicInit --> TablesInit
    TablesInit --> RidAlloc
    RidAlloc --> FindCorLib
    FindCorLib --> PdbInit
    PdbInit --> Ready
    
    subgraph "Metadata Streams"
        TablesStream["TablesStream (#~)"]
        StringsStream["StringsStream (#Strings)"]
        BlobStream["BlobStream (#Blob)"]
        GuidStream["GuidStream (#GUID)"]
        USStream["USStream (#US)"]
    end
    
    Streams --> TablesStream
    Streams --> StringsStream
    Streams --> BlobStream
    Streams --> GuidStream
    Streams --> USStream
```

**Sources:** [src/DotNet/ModuleDefMD.cs:344-382](), [src/DotNet/ModuleDefMD.cs:506-539]()

### Initialization Process Details

The constructor at [src/DotNet/ModuleDefMD.cs:358-382]() performs these steps:

1. **Store metadata reference** - Save the `MetadataBase` instance
2. **Set module context** - Apply the provided or default context
3. **Call Initialize()** - Set up lazy lists for all metadata tables (line 368)
4. **Read basic properties** - Read module name, MVID, and file characteristics (lines 370-379)
5. **Find corlib** - Locate or create the corlib AssemblyRef (line 380)
6. **Initialize PDB** - Load PDB if configured (line 381)

The `Initialize()` method at [src/DotNet/ModuleDefMD.cs:506-539]() creates `SimpleLazyList` instances for all 64 metadata tables. These lists support lazy instantiation of row objects on first access.

**Sources:** [src/DotNet/ModuleDefMD.cs:358-382](), [src/DotNet/ModuleDefMD.cs:506-539]()

---

## CorLib Assembly Reference

Every module needs a reference to the core library (corlib) that provides fundamental types like `System.Object`, `System.Int32`, etc. dnlib automatically detects the appropriate corlib reference during module loading.

### CorLib Detection Algorithm

```mermaid
graph TB
    Start["Find CorLib AssemblyRef"]
    CheckPreferred["Check Preferred CorLibs"]
    Found1{Found?}
    
    CheckStandard["Check Standard Names"]
    Found2{Found?}
    
    CheckSelfRef["Check if module IS corlib"]
    Found3{Has System.Object?}
    
    CreateDefault["Create Default CorLib Ref"]
    
    Start --> CheckPreferred
    CheckPreferred --> Found1
    Found1 -->|Yes| Return1["Return AssemblyRef"]
    Found1 -->|No| CheckStandard
    
    CheckStandard --> Found2
    Found2 -->|Yes| Return2["Return AssemblyRef"]
    Found2 -->|No| CheckSelfRef
    
    CheckSelfRef --> Found3
    Found3 -->|Yes| Return3["Create Self-Reference"]
    Found3 -->|No| CreateDefault
    
    CreateDefault --> Return4["Return Default (mscorlib)"]
    
    subgraph "Preferred CorLibs (with priority)"
        Mscorlib40["mscorlib 4.0.0.0"]
        Mscorlib20["mscorlib 2.0.0.0"]
        Silverlight["mscorlib 5.0.5.0 (Silverlight)"]
    end
    
    subgraph "Standard Names"
        SysPrivate["System.Private.CoreLib"]
        SysRuntime["System.Runtime"]
        NetStandard["netstandard"]
        Mscorlib["mscorlib"]
    end
```

**Sources:** [src/DotNet/ModuleDefMD.cs:566-627]()

### CorLib Search Priority

The algorithm at [src/DotNet/ModuleDefMD.cs:570-607]() searches in this order:

1. **Preferred corlibs** (lines 541-558) - Well-known corlib versions with priority scores:
   - mscorlib 4.0.0.0 (priority 100) - .NET Framework 4.x
   - mscorlib 2.0.0.0 (priority 90) - .NET Framework 2.0/3.5
   - mscorlib 5.0.5.0 (priority 80) - Silverlight
   - Other versions with lower priorities

2. **Standard corlib names** (lines 559-564, 587-596):
   - `System.Private.CoreLib` - .NET Core/5+
   - `System.Runtime` - .NET Standard contracts
   - `netstandard` - .NET Standard
   - `mscorlib` - .NET Framework

3. **Self-reference check** (lines 599-604) - If the module itself is a corlib (contains `System.Object`), create a self-referencing `AssemblyRef`

4. **Default fallback** (lines 613-627) - Create appropriate default based on runtime version

**Sources:** [src/DotNet/ModuleDefMD.cs:541-627]()

### Overriding CorLib Reference

You can override the automatic corlib detection:

```csharp
// Use System.Private.CoreLib for .NET Core
AssemblyRef coreLibRef = new AssemblyRefUser(
    "System.Private.CoreLib",
    new Version(6, 0, 0, 0),
    new PublicKeyToken("7cec85d7bea7798e"));

ModuleCreationOptions options = new ModuleCreationOptions(modCtx);
options.CorLibAssemblyRef = coreLibRef;

ModuleDefMD module = ModuleDefMD.Load(@"C:\assembly.dll", options);
```

**Sources:** [src/DotNet/ModuleCreationOptions.cs:39-43]()

---

## Metadata Access After Loading

Once loaded, `ModuleDefMD` provides access to the underlying metadata structures:

```csharp
ModuleDefMD module = ModuleDefMD.Load(@"C:\assembly.dll", modCtx);

// Access metadata streams
var tablesStream = module.TablesStream;    // #~ or #- tables
var stringsStream = module.StringsStream;  // #Strings heap
var blobStream = module.BlobStream;        // #Blob heap
var guidStream = module.GuidStream;        // #GUID heap
var usStream = module.USStream;            // #US heap

// Access metadata interface
var metadata = module.Metadata;

// Check module properties
Console.WriteLine($"Runtime: {module.RuntimeVersion}");
Console.WriteLine($"Machine: {module.Machine}");
Console.WriteLine($"Is IL Only: {module.IsILOnly}");
Console.WriteLine($"Is 32-bit: {module.Is32BitRequired}");
```

**Sources:** [src/DotNet/ModuleDefMD.cs:76-104]()

---

## Error Handling

Load methods throw exceptions when the input is invalid:

| Exception | Cause |
|-----------|-------|
| `BadImageFormatException` | Not a valid .NET file, or `AssemblyDef.Load()` called on a module without assembly table |
| `ArgumentNullException` | Null file path, data, or stream parameter |
| `ArgumentException` | Invalid stream length or invalid parameters |
| `IOException` | File I/O error |

```csharp
try
{
    ModuleDefMD module = ModuleDefMD.Load(@"C:\notdotnet.exe", modCtx);
}
catch (BadImageFormatException ex)
{
    Console.WriteLine($"Not a valid .NET file: {ex.Message}");
}
catch (IOException ex)
{
    Console.WriteLine($"File error: {ex.Message}");
}
```

When loading assemblies, if the module has no Assembly table, a `BadImageFormatException` is thrown at [src/DotNet/AssemblyDef.cs:377-378]().

**Sources:** [src/DotNet/AssemblyDef.cs:370-423](), [src/DotNet/ModuleDefMD.cs:332-341]()

---

# Page: Lazy Loading and Performance

# Lazy Loading and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



This document explains dnlib's lazy loading architecture and performance optimization strategies. These mechanisms are critical for efficiently reading large .NET assemblies without loading all metadata into memory immediately.

For information about loading modules and assemblies, see [Loading Modules and Assemblies](#3.1). For details about the underlying metadata table structures, see [Metadata Tables and Streams](#3.3).

---

## Purpose and Scope

dnlib employs extensive lazy loading throughout its reading pipeline to ensure:

- **Fast initial load times** - Opening an assembly reads only essential metadata
- **Low memory footprint** - Data is loaded only when accessed
- **Scalable performance** - Large assemblies with thousands of types remain responsive
- **Thread-safe access** - Concurrent reads are supported when compiled with `THREAD_SAFE`

This page covers the core lazy loading patterns used in dnlib, their implementation, and performance implications.

---

## Overview of Lazy Loading Architecture

When `ModuleDefMD.Load()` opens a PE file, it performs minimal initialization:

1. Parse PE headers and locate CLR metadata
2. Read metadata table row counts
3. Allocate RID (row identifier) ranges
4. Create empty lazy list structures

No types, methods, or fields are actually instantiated until code accesses them.

**Lazy Loading Flow Diagram**

```mermaid
graph TB
    Load["ModuleDefMD.Load()"] --> ParsePE["Parse PE File Structure"]
    ParsePE --> ReadTables["Read Metadata Table Headers"]
    ReadTables --> AllocRids["Allocate RID Ranges"]
    AllocRids --> CreateLists["Create Empty SimpleLazyList Instances"]
    CreateLists --> Ready["Module Ready - Fast!"]
    
    Ready --> Access["Client Accesses module.Types"]
    Access --> Check{"Types Initialized?"}
    Check -->|No| InitTypes["InitializeTypes()"]
    Check -->|Yes| ReturnCache["Return Cached List"]
    InitTypes --> CreateTypeDef["Create LazyList with RidList"]
    CreateTypeDef --> ReturnCache
    
    ReturnCache --> AccessType["Client Accesses types[0]"]
    AccessType --> LazyResolve["SimpleLazyList Resolves RID"]
    LazyResolve --> CreateTypeMD["Create TypeDefMD Instance"]
    CreateTypeMD --> Return["Return TypeDef"]
```

**Sources:**
- [src/DotNet/ModuleDefMD.cs:358-383]()
- [src/DotNet/ModuleDefMD.cs:506-539]()
- [src/DotNet/ModuleDefMD.cs:107-111]()

---

## SimpleLazyList Pattern

The `SimpleLazyList<T>` is dnlib's primary lazy loading data structure. It stores a factory function and creates objects on first access.

### Implementation Pattern

```mermaid
graph LR
    ModuleDefMD["ModuleDefMD"] --> CreateList["new SimpleLazyList<TypeDefMD>"]
    CreateList --> StoreFactory["Store: rid => new TypeDefMD(this, rid)"]
    
    Client["Client Code"] --> AccessIndex["list[42]"]
    AccessIndex --> CheckCache{"Item Cached?"}
    CheckCache -->|No| InvokeFactory["Invoke Factory with RID 43"]
    CheckCache -->|Yes| ReturnCached["Return Cached Instance"]
    InvokeFactory --> CacheResult["Cache Result"]
    CacheResult --> ReturnCached
```

### SimpleLazyList Usage in ModuleDefMD

| SimpleLazyList Field | Table | Factory Function | Line Reference |
|---------------------|-------|------------------|----------------|
| `listTypeRefMD` | TypeRef | `new TypeRefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:510]() |
| `listTypeDefMD` | TypeDef | `new TypeDefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:511]() |
| `listFieldDefMD` | Field | `new FieldDefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:512]() |
| `listMethodDefMD` | Method | `new MethodDefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:513]() |
| `listParamDefMD` | Param | `new ParamDefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:514]() |
| `listEventDefMD` | Event | `new EventDefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:521]() |
| `listPropertyDefMD` | Property | `new PropertyDefMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:522]() |
| `listGenericParamMD` | GenericParam | `new GenericParamMD(this, rid2)` | [src/DotNet/ModuleDefMD.cs:531]() |

### SimpleLazyList2 for Generic Context

Some metadata requires generic parameter context during resolution. `SimpleLazyList2<T>` accepts a `GenericParamContext` parameter:

| SimpleLazyList2 Field | Table | Factory Signature | Line Reference |
|----------------------|-------|-------------------|----------------|
| `listMemberRefMD` | MemberRef | `(rid2, gpContext) => new MemberRefMD(...)` | [src/DotNet/ModuleDefMD.cs:516]() |
| `listTypeSpecMD` | TypeSpec | `(rid2, gpContext) => new TypeSpecMD(...)` | [src/DotNet/ModuleDefMD.cs:524]() |
| `listMethodSpecMD` | MethodSpec | `(rid2, gpContext) => new MethodSpecMD(...)` | [src/DotNet/ModuleDefMD.cs:532]() |
| `listStandAloneSigMD` | StandAloneSig | `(rid2, gpContext) => new StandAloneSigMD(...)` | [src/DotNet/ModuleDefMD.cs:520]() |

**Sources:**
- [src/DotNet/ModuleDefMD.cs:34-58]()
- [src/DotNet/ModuleDefMD.cs:506-539]()

---

## LazyList Pattern for Collections

The `LazyList<T>` pattern is used for collections that are lazily populated from metadata tables. Unlike `SimpleLazyList`, this pattern integrates with parent objects (like `TypeDef` or `MethodDef`) and supports list listeners.

### LazyList Initialization Flow

```mermaid
sequenceDiagram
    participant Client
    participant TypeDef
    participant LazyList
    participant InitMethod
    participant TablesStream
    
    Client->>TypeDef: Access types.Fields property
    TypeDef->>TypeDef: Check if fields == null
    TypeDef->>InitMethod: InitializeFields()
    InitMethod->>LazyList: new LazyList<FieldDef>(this)
    InitMethod->>TypeDef: Interlocked.CompareExchange(ref fields, tmp, null)
    TypeDef->>Client: Return fields list
    
    Client->>LazyList: Access fields[0]
    LazyList->>TypeDef: Callback to resolve element
    TypeDef->>TablesStream: Read metadata row
    TablesStream->>TypeDef: Return FieldDefMD
    LazyList->>Client: Return FieldDef
```

### LazyList Usage in TypeDef

| LazyList Field | Contains | Initialization Method | Line Reference |
|---------------|----------|----------------------|----------------|
| `fields` | `FieldDef` | `InitializeFields()` | [src/DotNet/TypeDef.cs:233-236]() |
| `methods` | `MethodDef` | `InitializeMethods()` | [src/DotNet/TypeDef.cs:249-252]() |
| `genericParameters` | `GenericParam` | `InitializeGenericParameters()` | [src/DotNet/TypeDef.cs:263-266]() |
| `nestedTypes` | `TypeDef` | `InitializeNestedTypes()` | [src/DotNet/TypeDef.cs:429-432]() |
| `events` | `EventDef` | `InitializeEvents()` | [src/DotNet/TypeDef.cs:445-448]() |
| `properties` | `PropertyDef` | `InitializeProperties()` | [src/DotNet/TypeDef.cs:461-464]() |

### LazyList Usage in MethodDef

| LazyList Field | Contains | Initialization Method | Line Reference |
|---------------|----------|----------------------|----------------|
| `paramDefs` | `ParamDef` | `InitializeParamDefs()` | [src/DotNet/MethodDef.cs:127-130]() |
| `genericParameters` | `GenericParam` | `InitializeGenericParameters()` | [src/DotNet/MethodDef.cs:141-144]() |

**Sources:**
- [src/DotNet/TypeDef.cs:225-236]()
- [src/DotNet/TypeDef.cs:241-252]()
- [src/DotNet/MethodDef.cs:119-130]()

---

## Property Lazy Initialization Pattern

Individual properties use a lazy initialization pattern with boolean flags to track initialization state. This pattern is used for properties that may be null or require expensive computation.

### Standard Lazy Property Pattern

```mermaid
graph TB
    Access["Property Getter Called"] --> Check{"xxx_isInitialized?"}
    Check -->|Yes| ReturnCache["Return Cached Value"]
    Check -->|No| Acquire["Acquire Write Lock (if THREAD_SAFE)"]
    Acquire --> DoubleCheck{"Check Again"}
    DoubleCheck -->|Already Init| Release1["Release Lock"]
    DoubleCheck -->|Not Init| CallInit["Call GetXxx_NoLock()"]
    CallInit --> SetValue["Set xxx field"]
    SetValue --> SetFlag["Set xxx_isInitialized = true"]
    SetFlag --> Release2["Release Lock"]
    Release1 --> ReturnCache
    Release2 --> ReturnCache
```

### Lazy Properties in TypeDef

| Property | Backing Field | Initialized Flag | Init Method | Line Reference |
|----------|--------------|------------------|-------------|----------------|
| `BaseType` | `baseType` | `baseType_isInitialized` | `GetBaseType_NoLock()` | [src/DotNet/TypeDef.cs:181-217]() |
| `ClassLayout` | `classLayout` | `classLayout_isInitialized` | `GetClassLayout_NoLock()` | [src/DotNet/TypeDef.cs:301-344]() |
| `DeclaringType2` | `declaringType2` | `declaringType2_isInitialized` | `GetDeclaringType2_NoLock()` | [src/DotNet/TypeDef.cs:380-416]() |
| `Module2` | `module2` | `module2_isInitialized` | `GetModule2_NoLock()` | [src/DotNet/TypeDef.cs:96-132]() |

### Lazy Properties in MethodDef

| Property | Backing Field | Initialized Flag | Init Method | Line Reference |
|----------|--------------|------------------|-------------|----------------|
| `ImplMap` | `implMap` | `implMap_isInitialized` | `GetImplMap_NoLock()` | [src/DotNet/MethodDef.cs:161-197]() |
| `MethodBody` | `methodBody` | `methodBody_isInitialized` | `GetMethodBody_NoLock()` | [src/DotNet/MethodDef.cs:205-237]() |

### Lazy Properties in FieldDef

| Property | Backing Field | Initialized Flag | Init Method | Line Reference |
|----------|--------------|------------------|-------------|----------------|
| `FieldOffset` | `fieldOffset` | `fieldOffset_isInitialized` | `GetFieldOffset_NoLock()` | [src/DotNet/FieldDef.cs:118-154]() |
| `MarshalType` | `marshalType` | `marshalType_isInitialized` | `GetMarshalType_NoLock()` | [src/DotNet/FieldDef.cs:157-193]() |
| `RVA` | `rva` | `rva_isInitialized` | `GetRVA_NoLock()` | [src/DotNet/FieldDef.cs:202-238]() |
| `InitialValue` | `initialValue` | `initialValue_isInitialized` | `GetInitialValue_NoLock()` | [src/DotNet/FieldDef.cs:245-283]() |
| `Constant` | `constant` | `constant_isInitialized` | `GetConstant_NoLock()` | [src/DotNet/FieldDef.cs:328-364]() |

**Sources:**
- [src/DotNet/TypeDef.cs:181-217]()
- [src/DotNet/MethodDef.cs:161-197]()
- [src/DotNet/FieldDef.cs:118-154]()
- [src/DotNet/ModuleDef.cs:221-287]()

---

## Thread Safety Considerations

dnlib supports thread-safe concurrent reads when compiled with the `THREAD_SAFE` conditional compilation symbol. Thread safety is implemented using read-write locks around lazy initialization code.

### Thread-Safe Lazy Initialization

```mermaid
graph TB
    Thread1["Thread 1: Get BaseType"] --> Lock1["EnterWriteLock()"]
    Thread2["Thread 2: Get BaseType"] --> Lock2["EnterWriteLock() - Blocks"]
    Lock1 --> Check1{"Already Init?"}
    Check1 -->|No| Init1["Initialize baseType"]
    Init1 --> Set1["Set baseType_isInitialized = true"]
    Set1 --> Release1["ExitWriteLock()"]
    Release1 --> Lock2Acquired["Thread 2 Acquires Lock"]
    Lock2Acquired --> Check2{"Already Init?"}
    Check2 -->|Yes| Release2["ExitWriteLock() - No Init"]
    Release2 --> Both["Both Threads Continue"]
```

### Lock Usage Pattern

All lazy property initialization follows this pattern when `THREAD_SAFE` is defined:

```
void InitializeProperty() {
#if THREAD_SAFE
    theLock.EnterWriteLock(); try {
#endif
    if (property_isInitialized)
        return;
    property = GetProperty_NoLock();
    property_isInitialized = true;
#if THREAD_SAFE
    } finally { theLock.ExitWriteLock(); }
#endif
}
```

### Thread-Safe Classes

| Class | Lock Field | Usage |
|-------|-----------|-------|
| `ModuleDef` | `theLock` | Protects entry points, VTable fixups, Win32 resources | [src/DotNet/ModuleDef.cs:34]() |
| `TypeDef` | `theLock` | Protects base type, declaring type, module, class layout | [src/DotNet/TypeDef.cs:24]() |
| `MethodDef` | `theLock` | Protects method body, impl map | [src/DotNet/MethodDef.cs:28]() |
| `FieldDef` | `theLock` | Protects field offset, marshal type, RVA, initial value | [src/DotNet/FieldDef.cs:23]() |
| `PropertyDef` | `theLock` | Protects constant value | [src/DotNet/PropertyDef.cs:22]() |
| `EventDef` | `theLock` | Protects event methods | [src/DotNet/EventDef.cs:22]() |

**Note:** Collection initialization (e.g., `InitializeFields()`) uses `Interlocked.CompareExchange()` instead of locks for better performance:

```csharp
protected virtual void InitializeFields() =>
    Interlocked.CompareExchange(ref fields, new LazyList<FieldDef>(this), null);
```

This ensures only one thread creates the list, and the first successful assignment wins.

**Sources:**
- [src/DotNet/TypeDef.cs:23-25]()
- [src/DotNet/TypeDef.cs:203-213]()
- [src/DotNet/ModuleDef.cs:33-35]()
- [src/DotNet/MethodDef.cs:27-29]()

---

## Performance Optimization Strategies

### Two-Tier Type Loading

`ModuleDefMD` implements a two-tier approach for loading types:

1. **Tier 1 - InitializeTypes()**: Creates a `LazyList<TypeDef>` with a `RidList` of non-nested class RIDs
2. **Tier 2 - On Access**: Resolves individual RIDs to `TypeDefMD` instances via `ResolveTypeDef(rid)`

```mermaid
graph LR
    Access["module.Types[5]"] --> LazyList["LazyList<TypeDef>"]
    LazyList --> GetRID["Get RID from RidList: list[5]"]
    GetRID --> Resolve["ResolveTypeDef(rid)"]
    Resolve --> SimpleLazy["listTypeDefMD[rid - 1]"]
    SimpleLazy --> Create["new TypeDefMD(this, rid)"]
    Create --> Return["Return TypeDef"]
```

This approach minimizes allocations. For an assembly with 1000 types:
- Without lazy loading: 1000+ `TypeDef` objects created immediately
- With lazy loading: Only accessed types are created

**Sources:**
- [src/DotNet/ModuleDefMD.cs:107-111]()
- [src/DotNet/ModuleDef.cs:189-200]()
- [src/DotNet/ModuleDefMD.cs:718-723]()

### Freeing Method Bodies

Method bodies (CIL instructions) consume significant memory. dnlib allows freeing method bodies after analysis:

```csharp
public void FreeMethodBody() {
    if (!CanFreeMethodBody)
        return;
    if (!methodBody_isInitialized)
        return;
#if THREAD_SAFE
    theLock.EnterWriteLock(); try {
#endif
    methodBody = null;
    methodBody_isInitialized = false;
#if THREAD_SAFE
    } finally { theLock.ExitWriteLock(); }
#endif
}
```

This is useful when processing many methods sequentially - analyze one method, free its body, move to the next.

**Sources:**
- [src/DotNet/MethodDef.cs:244-257]()
- [src/DotNet/MethodDef.cs:265]()

### TypeDefFinder Cache

`ModuleDef` provides an optional cache for fast type lookups:

```csharp
public bool EnableTypeDefFindCache {
    get => TypeDefFinder.IsCacheEnabled;
    set => TypeDefFinder.IsCacheEnabled = value;
}
```

**Performance Characteristics:**

| Operation | Cache Disabled | Cache Enabled |
|-----------|---------------|---------------|
| `Find("System.String", false)` | O(n) - linear search | O(1) - hash lookup |
| Memory overhead | None | ~8-16 bytes per type |
| Restrictions | None | Types must not be renamed/moved |

**Important:** Only enable the cache if:
- Types keep their exact name, namespace, and declaring type
- No types are added or removed from the module
- Nested type relationships don't change

If types are modified, call `ResetTypeDefFindCache()` before re-enabling.

**Sources:**
- [src/DotNet/ModuleDef.cs:441-444]()
- [src/DotNet/ModuleDef.cs:409-415]()

---

## Caching in Resolution System

The resolution system employs multi-level caching to avoid redundant disk I/O and metadata parsing.

### AssemblyResolver Cache

```mermaid
graph TB
    Resolve["Resolve TypeRef"] --> AsmCache{"Assembly in Cache?"}
    AsmCache -->|Yes| FastPath["Return Cached AssemblyDef"]
    AsmCache -->|No| SearchGAC["Search GAC"]
    SearchGAC --> SearchPaths["Search Custom Paths"]
    SearchPaths --> Load["Load from Disk"]
    Load --> AddCache["Add to AssemblyResolver Cache"]
    AddCache --> FastPath
    
    FastPath --> TypeCache{"EnableTypeDefCache?"}
    TypeCache -->|Yes| O1["O(1) Type Lookup"]
    TypeCache -->|No| LinearSearch["O(n) Linear Search"]
    O1 --> ReturnType["Return TypeDef"]
    LinearSearch --> ReturnType
```

### Cache Layers

| Cache Level | Location | Purpose | Performance Impact |
|------------|----------|---------|-------------------|
| **SimpleLazyList** | Per-table in `ModuleDefMD` | Cache resolved metadata objects | Avoids re-creating same TypeDef/MethodDef/etc |
| **LazyList** | Per-collection in TypeDef/MethodDef | Cache member collections | Avoids re-reading table rows |
| **AssemblyResolver** | Module context | Cache loaded assemblies | Avoids re-loading same assembly from disk |
| **TypeDefFinder** | Per-module (optional) | Hash-based type lookup | O(1) vs O(n) for Find() operations |

**Sources:**
- High-level architecture Diagram 6 (provided in context)
- [src/DotNet/ModuleDef.cs:409-415]()

---

## Memory Management Implications

### Memory Usage Comparison

**Scenario:** Assembly with 1000 types, 10,000 methods

| Approach | Types Loaded | Methods Loaded | Approximate Memory |
|----------|--------------|----------------|-------------------|
| **Eager Loading** | 1000 immediately | 10,000 immediately | ~50-100 MB |
| **Lazy Loading (Minimal Access)** | ~10 accessed | ~50 accessed | ~500 KB - 1 MB |
| **Lazy Loading (Full Iteration)** | 1000 eventually | 10,000 eventually | ~50-100 MB (same as eager) |

### When Lazy Loading Helps Most

**✓ Best Use Cases:**
- Analyzing specific types or methods (e.g., finding main entry point)
- Extracting metadata without reading method bodies
- Processing assemblies in streaming fashion (analyze type, free, next type)
- Tools that search for specific patterns without full enumeration

**✗ Limited Benefit:**
- Full assembly enumeration (`module.GetTypes()` iterates all)
- Deep analysis requiring all metadata
- Serialization/cloning of entire module

### Controlling Memory Footprint

```csharp
// Load module with minimal memory
var module = ModuleDefMD.Load("large.dll");

// Access only what's needed
var mainType = module.Find("Program", false);
var mainMethod = mainType.FindMethod("Main");
var body = mainMethod.Body;

// Free method body after analysis
mainMethod.FreeMethodBody();

// Enable cache only if types are stable
module.EnableTypeDefFindCache = true;
var foundType = module.Find("System.String", false);  // O(1)
```

**Sources:**
- [src/DotNet/ModuleDef.cs:441-444]()
- [src/DotNet/MethodDef.cs:244-257]()

---

## Best Practices

### Do's

1. **Access only what you need** - Don't enumerate `module.Types` unless necessary
2. **Free method bodies** after analysis in streaming scenarios
3. **Enable TypeDefFindCache** for repeated lookups if types are stable
4. **Use THREAD_SAFE builds** when reading from multiple threads
5. **Dispose modules** when done to free PDB state and caches

### Don'ts

1. **Don't enable TypeDefFindCache** if you're modifying type names/structure
2. **Don't assume eager loading** - collections may be empty until accessed
3. **Don't repeatedly resolve** the same TypeRef - cache the result
4. **Don't forget Interlocked semantics** - initialization checks can race

### Example: Efficient Type Analysis

```csharp
using (var module = ModuleDefMD.Load("app.dll")) {
    // Fast: Only loads types accessed in loop
    foreach (var type in module.Types) {
        if (!type.IsPublic) continue;
        
        // Only load methods for public types
        foreach (var method in type.Methods) {
            if (method.IsConstructor) {
                // Method body loaded here if needed
                var body = method.Body;
                // ... analyze ...
                
                // Free immediately if memory-constrained
                method.FreeMethodBody();
            }
        }
    }
    
    // Cache will be disposed here
}
```

**Sources:**
- [src/DotNet/ModuleDef.cs:854-857]()
- [src/DotNet/ModuleDef.cs:876-878]()

---

## Summary

dnlib's lazy loading architecture provides:

- **SimpleLazyList<T>** - Per-RID object creation from metadata tables
- **LazyList<T>** - Collection-level lazy initialization with list listener support  
- **Property lazy pattern** - Individual expensive properties with initialization flags
- **Thread-safe initialization** - Read-write locks protect concurrent access
- **Multi-level caching** - From SimpleLazyList to AssemblyResolver to TypeDefFinder
- **Memory management** - Free method bodies, enable caches selectively

This design enables dnlib to efficiently handle assemblies ranging from small libraries to large frameworks like mscorlib without loading unnecessary data into memory.

---

# Page: Metadata Tables and Streams

# Metadata Tables and Streams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/MD/IRowReaders.cs](src/DotNet/MD/IRowReaders.cs)
- [src/DotNet/MD/RidList.cs](src/DotNet/MD/RidList.cs)
- [src/DotNet/MD/TablesStream.cs](src/DotNet/MD/TablesStream.cs)
- [src/DotNet/MD/TablesStream_Read.cs](src/DotNet/MD/TablesStream_Read.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)

</details>



This page provides a detailed technical reference for dnlib's low-level metadata reading infrastructure, specifically the `TablesStream` class and associated metadata heaps (#Strings, #Blob, #GUID, #US). This layer sits between the raw PE file format and the high-level object model (`TypeDef`, `MethodDef`, etc.).

**Purpose and Scope**: This page covers the binary metadata tables and stream structures defined in the ECMA-335 specification. For information about the high-level API that uses these tables (e.g., `ModuleDefMD`, `TypeDefMD`), see [Loading Modules and Assemblies](#3.1). For details about lazy loading patterns built on top of this infrastructure, see [Lazy Loading and Performance](#3.2).

---

## Overview of Metadata Architecture

.NET assemblies store metadata in a series of binary streams within the CLR header. dnlib provides direct access to these streams through specialized reader classes.

```mermaid
graph TB
    PEFile["PE File (.dll/.exe)"]
    CLRHeader["CLR Header<br/>(IMAGE_COR20_HEADER)"]
    MetadataRoot["Metadata Root"]
    
    subgraph "Metadata Streams"
        TablesStream["#~ or #-<br/>TablesStream<br/>Metadata Tables"]
        StringsStream["#Strings<br/>StringsStream<br/>String Heap"]
        BlobStream["#Blob<br/>BlobStream<br/>Binary Data Heap"]
        GuidStream["#GUID<br/>GuidStream<br/>GUID Heap"]
        USStream["#US<br/>USStream<br/>User String Heap"]
    end
    
    subgraph "64 Metadata Tables"
        ModuleTable["Module Table"]
        TypeDefTable["TypeDef Table"]
        TypeRefTable["TypeRef Table"]
        MethodTable["Method Table"]
        FieldTable["Field Table"]
        ParamTable["Param Table"]
        OtherTables["...58 other tables"]
    end
    
    PEFile --> CLRHeader
    CLRHeader --> MetadataRoot
    MetadataRoot --> TablesStream
    MetadataRoot --> StringsStream
    MetadataRoot --> BlobStream
    MetadataRoot --> GuidStream
    MetadataRoot --> USStream
    
    TablesStream --> ModuleTable
    TablesStream --> TypeDefTable
    TablesStream --> TypeRefTable
    TablesStream --> MethodTable
    TablesStream --> FieldTable
    TablesStream --> ParamTable
    TablesStream --> OtherTables
    
    ModuleTable -.references.-> StringsStream
    TypeDefTable -.references.-> StringsStream
    MethodTable -.references.-> BlobStream
    ModuleTable -.references.-> GuidStream
```

**Sources**: [src/DotNet/MD/TablesStream.cs:1-395](), [src/DotNet/ModuleDefMD.cs:76-104]()

---

## TablesStream Class

The `TablesStream` class provides access to the metadata tables stream (named `#~` for standard metadata or `#-` for Edit-and-Continue metadata). It parses the stream header and provides access to all 64 possible metadata tables.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `Version` | `ushort` | Tables header version (major in upper 8 bits, minor in lower 8 bits) |
| `Flags` | `MDStreamFlags` | Stream flags (BigStrings, BigGUID, BigBlob, etc.) |
| `ValidMask` | `ulong` | Bit mask indicating which tables are present |
| `SortedMask` | `ulong` | Bit mask indicating which tables are sorted |
| `MDTables` | `MDTable[]` | Array of all 64 metadata tables |

```mermaid
graph LR
    TablesStream["TablesStream"]
    Header["Stream Header"]
    
    subgraph "Header Fields"
        Reserved1["Reserved1: uint"]
        Version["Version: byte+byte"]
        Flags["Flags: MDStreamFlags"]
        ValidMask["ValidMask: ulong<br/>(64 bits for 64 tables)"]
        SortedMask["SortedMask: ulong"]
    end
    
    subgraph "Table Data"
        MDTable0["MDTable[0]<br/>Module"]
        MDTable1["MDTable[1]<br/>TypeRef"]
        MDTable2["MDTable[2]<br/>TypeDef"]
        MDTableN["MDTable[63]<br/>CustomDebugInfo"]
    end
    
    TablesStream --> Header
    TablesStream --> MDTable0
    TablesStream --> MDTable1
    TablesStream --> MDTable2
    TablesStream --> MDTableN
    
    Header --> Reserved1
    Header --> Version
    Header --> Flags
    Header --> ValidMask
    Header --> SortedMask
```

**Sources**: [src/DotNet/MD/TablesStream.cs:10-82](), [src/DotNet/MD/TablesStream.cs:100-134]()

### Initialization Process

The `Initialize` method parses the tables stream header and creates `MDTable` instances for each present table:

```mermaid
flowchart TD
    Start["TablesStream.Initialize(typeSystemTableRows, forceAllBig)"]
    ReadHeader["Read Stream Header<br/>- Reserved1<br/>- MajorVersion, MinorVersion<br/>- Flags<br/>- Log2Rid<br/>- ValidMask<br/>- SortedMask"]
    
    ReadRowCounts["Read Row Counts<br/>For each bit set in ValidMask:<br/>Read uint row count"]
    
    CreateTables["Create MDTable[] array<br/>Size = 64 tables"]
    
    CalculateSizes["DotNetTableSizes.InitializeSizes()<br/>- Calculate column sizes<br/>- Determine 2 vs 4 byte columns<br/>- Based on row counts"]
    
    AssignReaders["InitializeMdTableReaders()<br/>- Assign DataReader to each table<br/>- Calculate data positions"]
    
    InitProps["InitializeTables()<br/>- Assign MDTable instances to properties<br/>- ModuleTable, TypeDefTable, etc."]
    
    Start --> ReadHeader
    ReadHeader --> ReadRowCounts
    ReadRowCounts --> CreateTables
    CreateTables --> CalculateSizes
    CalculateSizes --> AssignReaders
    AssignReaders --> InitProps
    InitProps --> End["Initialized"]
```

**Sources**: [src/DotNet/MD/TablesStream.cs:197-270](), [src/DotNet/MD/TablesStream.cs:275-291](), [src/DotNet/MD/TablesStream.cs:293-347]()

---

## The 64 Metadata Tables

The ECMA-335 specification defines 64 possible metadata tables. The `TablesStream` class exposes properties for each standard table:

### Core Type System Tables

| Table | Property | Purpose |
|-------|----------|---------|
| `Module` (0x00) | `ModuleTable` | Module definition (one row) |
| `TypeRef` (0x01) | `TypeRefTable` | References to external types |
| `TypeDef` (0x02) | `TypeDefTable` | Type definitions in this module |
| `FieldPtr` (0x03) | `FieldPtrTable` | Indirection table for fields (Edit-and-Continue) |
| `Field` (0x04) | `FieldTable` | Field definitions |
| `MethodPtr` (0x05) | `MethodPtrTable` | Indirection table for methods (Edit-and-Continue) |
| `Method` (0x06) | `MethodTable` | Method definitions |
| `ParamPtr` (0x07) | `ParamPtrTable` | Indirection table for parameters |
| `Param` (0x08) | `ParamTable` | Parameter definitions |

### Member and Attribute Tables

| Table | Property | Purpose |
|-------|----------|---------|
| `InterfaceImpl` (0x09) | `InterfaceImplTable` | Interface implementations |
| `MemberRef` (0x0A) | `MemberRefTable` | References to external fields/methods |
| `Constant` (0x0B) | `ConstantTable` | Constant values for fields/params/properties |
| `CustomAttribute` (0x0C) | `CustomAttributeTable` | Custom attributes |
| `FieldMarshal` (0x0D) | `FieldMarshalTable` | Marshaling information |
| `DeclSecurity` (0x0E) | `DeclSecurityTable` | Security declarations |
| `ClassLayout` (0x0F) | `ClassLayoutTable` | Type layout information |

### Assembly and Module Tables

| Table | Property | Purpose |
|-------|----------|---------|
| `Assembly` (0x20) | `AssemblyTable` | Assembly definition (one row if assembly) |
| `AssemblyRef` (0x23) | `AssemblyRefTable` | References to external assemblies |
| `File` (0x26) | `FileTable` | Files in multi-file assembly |
| `ExportedType` (0x27) | `ExportedTypeTable` | Types forwarded to other assemblies |
| `ManifestResource` (0x28) | `ManifestResourceTable` | Embedded or external resources |
| `ModuleRef` (0x1A) | `ModuleRefTable` | References to external modules |

### Generic and Specification Tables

| Table | Property | Purpose |
|-------|----------|---------|
| `GenericParam` (0x2A) | `GenericParamTable` | Generic type/method parameters |
| `GenericParamConstraint` (0x2C) | `GenericParamConstraintTable` | Constraints on generic parameters |
| `TypeSpec` (0x1B) | `TypeSpecTable` | Instantiated generic types, arrays, pointers |
| `MethodSpec` (0x2B) | `MethodSpecTable` | Instantiated generic methods |
| `StandAloneSig` (0x11) | `StandAloneSigTable` | Standalone signatures (for calli, etc.) |

### Portable PDB Tables

| Table | Property | Purpose |
|-------|----------|---------|
| `Document` (0x30) | `DocumentTable` | Source file documents |
| `MethodDebugInformation` (0x31) | `MethodDebugInformationTable` | Debug info for methods |
| `LocalScope` (0x32) | `LocalScopeTable` | Local variable scopes |
| `LocalVariable` (0x33) | `LocalVariableTable` | Local variables |
| `LocalConstant` (0x34) | `LocalConstantTable` | Local constants |
| `ImportScope` (0x35) | `ImportScopeTable` | Import scopes for debugger |
| `CustomDebugInformation` (0x37) | `CustomDebugInformationTable` | Custom debug info |

**Sources**: [src/DotNet/MD/TablesStream.cs:28-81](), [src/DotNet/MD/TablesStream.cs:293-347]()

---

## Reading Table Rows

Each table row is identified by a **RID (Row ID)**, a 1-based index into the table. The `TablesStream` provides `TryRead*Row` methods for reading raw row data from each table.

### Row Access Pattern

```mermaid
sequenceDiagram
    participant Client
    participant TablesStream
    participant MDTable
    participant DataReader
    
    Client->>TablesStream: TryReadTypeDefRow(rid, out row)
    TablesStream->>TablesStream: Get TypeDefTable
    TablesStream->>MDTable: Check if RID valid
    MDTable-->>TablesStream: IsInvalidRID(rid) ?
    
    alt Invalid RID
        TablesStream-->>Client: return false
    else Valid RID
        TablesStream->>MDTable: Get DataReader
        TablesStream->>DataReader: Position = (rid-1) * RowSize
        TablesStream->>DataReader: Read columns using ColumnInfo
        DataReader-->>TablesStream: Raw column values
        TablesStream->>TablesStream: Create RawTypeDefRow struct
        TablesStream-->>Client: return true, row
    end
```

**Sources**: [src/DotNet/MD/TablesStream_Read.cs:52-73]()

### Example: Reading TypeDef Row

The `TryReadTypeDefRow` method reads a `TypeDef` table row:

```mermaid
graph LR
    TryReadTypeDefRow["TryReadTypeDefRow(rid, out row)"]
    GetTable["Get TypeDefTable"]
    ValidateRID["Check if rid is valid"]
    Position["Calculate position:<br/>(rid - 1) * RowSize"]
    
    subgraph "Read Columns"
        Col0["Flags: uint32"]
        Col1["Name: Strings index"]
        Col2["Namespace: Strings index"]
        Col3["Extends: Coded index"]
        Col4["FieldList: Field RID"]
        Col5["MethodList: Method RID"]
    end
    
    CreateStruct["Create RawTypeDefRow<br/>with column values"]
    
    TryReadTypeDefRow --> GetTable
    GetTable --> ValidateRID
    ValidateRID --> Position
    Position --> Col0
    Col0 --> Col1
    Col1 --> Col2
    Col2 --> Col3
    Col3 --> Col4
    Col4 --> Col5
    Col5 --> CreateStruct
```

**Sources**: [src/DotNet/MD/TablesStream_Read.cs:52-73]()

### RidList Structure

The `RidList` struct efficiently stores lists of row IDs, commonly used for navigation (e.g., "get all methods in this type"):

| Property | Description |
|----------|-------------|
| `Count` | Number of RIDs in the list |
| `this[int index]` | Indexer to get the RID at a given position |
| `GetEnumerator()` | Iterate over all RIDs |

**Implementation Detail**: `RidList` can store either a contiguous range (`startRid` + `length`) or a non-contiguous list (`IList<uint>`), choosing the most memory-efficient representation.

**Sources**: [src/DotNet/MD/RidList.cs:1-142]()

---

## Column and Row Readers

dnlib supports custom column and row readers for advanced scenarios like in-memory patching or virtualization.

### IColumnReader Interface

The `IColumnReader` interface allows overriding individual column reads:

```mermaid
classDiagram
    class IColumnReader {
        <<interface>>
        +ReadColumn(MDTable, rid, ColumnInfo, out value) bool
    }
    
    class TablesStream {
        +IColumnReader ColumnReader
        +MDTable[] MDTables
    }
    
    class MDTable {
        +TableInfo TableInfo
        +ColumnInfo[] Columns
        +uint Rows
    }
    
    class ColumnInfo {
        +string Name
        +int Size
        +int Offset
    }
    
    TablesStream --> IColumnReader
    TablesStream --> MDTable
    MDTable --> ColumnInfo
```

**Use Case**: When `ColumnReader` is set, `TablesStream` will call `ReadColumn` for each column read. If it returns `true`, the provided value is used; otherwise, the original table data is read.

**Sources**: [src/DotNet/MD/IRowReaders.cs:4-18](), [src/DotNet/MD/TablesStream.cs:86-89]()

### IRowReader Interface

The `IRowReader<TRow>` interface allows overriding entire row reads:

```mermaid
classDiagram
    class IRowReader~TRow~ {
        <<interface>>
        +TryReadRow(rid, out row) bool
    }
    
    class TablesStream {
        +IRowReader~RawMethodRow~ MethodRowReader
    }
    
    class RawMethodRow {
        <<struct>>
        +uint RVA
        +ushort ImplFlags
        +ushort Flags
        +uint Name
        +uint Signature
        +uint ParamList
    }
    
    TablesStream --> IRowReader~TRow~
    IRowReader~TRow~ ..> RawMethodRow : uses
```

**Use Case**: The `MethodRowReader` property specifically allows overriding `Method` table reads. This is used internally for method decryption scenarios.

**Sources**: [src/DotNet/MD/IRowReaders.cs:20-33](), [src/DotNet/MD/TablesStream.cs:94-97]()

---

## Metadata Heap Streams

In addition to the tables stream, metadata includes several heap streams that store variable-length data referenced by table columns.

### The Four Heaps

```mermaid
graph TB
    subgraph "Table Columns"
        NameCol["TypeDef.Name<br/>(Strings index)"]
        SigCol["Method.Signature<br/>(Blob index)"]
        MvidCol["Module.Mvid<br/>(GUID index)"]
        LdstrOp["ldstr IL instruction<br/>(US index)"]
    end
    
    subgraph "Heap Streams"
        StringsHeap["#Strings Stream<br/>StringsStream<br/>Null-terminated UTF-8 strings"]
        BlobHeap["#Blob Stream<br/>BlobStream<br/>Length-prefixed binary data"]
        GuidHeap["#GUID Stream<br/>GuidStream<br/>16-byte GUIDs"]
        USHeap["#US Stream<br/>USStream<br/>User strings (length-prefixed UTF-16)"]
    end
    
    NameCol -.index.-> StringsHeap
    SigCol -.index.-> BlobHeap
    MvidCol -.index.-> GuidHeap
    LdstrOp -.index.-> USHeap
```

### Access via ModuleDefMD

The `ModuleDefMD` class exposes all heap streams:

| Property | Type | Purpose |
|----------|------|---------|
| `TablesStream` | `TablesStream` | Access to metadata tables |
| `StringsStream` | `StringsStream` | Read strings by index |
| `BlobStream` | `BlobStream` | Read binary data by index |
| `GuidStream` | `GuidStream` | Read GUIDs by index |
| `USStream` | `USStream` | Read user strings by index |

**Sources**: [src/DotNet/ModuleDefMD.cs:76-104]()

### Big vs. Small Heap Indices

The size of heap indices (2 bytes vs. 4 bytes) is determined by the `MDStreamFlags` in the tables stream header:

| Flag | Condition | Column Size |
|------|-----------|-------------|
| `BigStrings` | #Strings heap ≥ 64KB | 4 bytes |
| `BigBlob` | #Blob heap ≥ 64KB | 4 bytes |
| `BigGUID` | #GUID heap has > 65535 entries | 4 bytes |

**Sources**: [src/DotNet/MD/TablesStream.cs:140-153]()

---

## Integration with ModuleDefMD

The `ModuleDefMD` class uses `TablesStream` to lazily initialize metadata objects. When a module is loaded, only the stream headers are parsed initially.

### Lazy Table Access Pattern

```mermaid
sequenceDiagram
    participant Client
    participant ModuleDefMD
    participant TablesStream
    participant SimpleLazyList
    
    Client->>ModuleDefMD: ResolveTypeDef(rid)
    ModuleDefMD->>SimpleLazyList: listTypeDefMD[rid - 1]
    
    alt First access
        SimpleLazyList->>SimpleLazyList: Create TypeDefMD(this, rid)
        SimpleLazyList->>TablesStream: TryReadTypeDefRow(rid, out row)
        TablesStream-->>SimpleLazyList: RawTypeDefRow
        SimpleLazyList->>SimpleLazyList: Cache TypeDefMD instance
    end
    
    SimpleLazyList-->>ModuleDefMD: TypeDefMD instance
    ModuleDefMD-->>Client: TypeDef
```

### Initialization of Table Lists

During `ModuleDefMD` construction, it creates `SimpleLazyList` instances for each table type:

```
listTypeDefMD = new SimpleLazyList<TypeDefMD>(
    ts.TypeDefTable.Rows, 
    rid2 => new TypeDefMD(this, rid2)
);

listMethodDefMD = new SimpleLazyList<MethodDefMD>(
    ts.MethodTable.Rows, 
    rid2 => new MethodDefMD(this, rid2)
);

listFieldDefMD = new SimpleLazyList<FieldDefMD>(
    ts.FieldTable.Rows, 
    rid2 => new FieldDefMD(this, rid2)
);
```

This pattern defers object creation until the specific row is accessed, minimizing memory usage and startup time for large assemblies.

**Sources**: [src/DotNet/ModuleDefMD.cs:506-539]()

---

## Table-Specific Row Structures

Each `TryRead*Row` method returns a `Raw*Row` struct containing the raw column values. These structs are defined in the generated code and have fields corresponding to ECMA-335 table definitions.

### Example Raw Row Structures

**RawModuleRow** (Module table):
```
struct RawModuleRow {
    ushort Generation;
    uint Name;          // #Strings index
    uint Mvid;          // #GUID index
    uint EncId;         // #GUID index
    uint EncBaseId;     // #GUID index
}
```

**RawTypeRefRow** (TypeRef table):
```
struct RawTypeRefRow {
    uint ResolutionScope;  // Coded index: Module, ModuleRef, AssemblyRef, TypeRef
    uint Name;             // #Strings index
    uint Namespace;        // #Strings index
}
```

**RawMethodRow** (Method table):
```
struct RawMethodRow {
    uint RVA;           // Relative Virtual Address of method body
    ushort ImplFlags;   // MethodImplAttributes
    ushort Flags;       // MethodAttributes
    uint Name;          // #Strings index
    uint Signature;     // #Blob index
    uint ParamList;     // First Param RID
}
```

**Sources**: [src/DotNet/MD/TablesStream_Read.cs:8-28](), [src/DotNet/MD/TablesStream_Read.cs:31-49](), [src/DotNet/MD/TablesStream_Read.cs:133-157]()

---

## Resolving Token to Object

The `ModuleDefMD.ResolveToken` method demonstrates how RIDs are resolved to high-level objects:

```mermaid
flowchart TD
    ResolveToken["ResolveToken(token, gpContext)"]
    ExtractTable["Extract Table from token<br/>MDToken.ToTable(token)"]
    ExtractRID["Extract RID from token<br/>MDToken.ToRID(token)"]
    
    Switch{"Switch on Table"}
    
    Module["Table.Module<br/>→ ResolveModule(rid)"]
    TypeDef["Table.TypeDef<br/>→ ResolveTypeDef(rid)"]
    Method["Table.Method<br/>→ ResolveMethod(rid)"]
    Field["Table.Field<br/>→ ResolveField(rid)"]
    TypeRef["Table.TypeRef<br/>→ ResolveTypeRef(rid)"]
    MemberRef["Table.MemberRef<br/>→ ResolveMemberRef(rid, gpContext)"]
    Other["Other tables..."]
    
    GetFromList["Access SimpleLazyList<br/>at index [rid - 1]"]
    CreateIfNeeded["Create *MD object if needed<br/>(lazy initialization)"]
    
    ResolveToken --> ExtractTable
    ExtractTable --> ExtractRID
    ExtractRID --> Switch
    
    Switch --> Module
    Switch --> TypeDef
    Switch --> Method
    Switch --> Field
    Switch --> TypeRef
    Switch --> MemberRef
    Switch --> Other
    
    Module --> GetFromList
    TypeDef --> GetFromList
    Method --> GetFromList
    Field --> GetFromList
    GetFromList --> CreateIfNeeded
    CreateIfNeeded --> Return["Return IMDTokenProvider"]
```

**Sources**: [src/DotNet/ModuleDefMD.cs:666-702](), [src/DotNet/ModuleDefMD.cs:709-865]()

---

## Summary Table: Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `TablesStream` | [src/DotNet/MD/TablesStream.cs]() | Main class for accessing metadata tables |
| `MDTable` | Referenced in TablesStream | Represents a single metadata table |
| `RidList` | [src/DotNet/MD/RidList.cs]() | Efficient storage of row ID lists |
| `IColumnReader` | [src/DotNet/MD/IRowReaders.cs]() | Interface for custom column reading |
| `IRowReader<TRow>` | [src/DotNet/MD/IRowReaders.cs]() | Interface for custom row reading |
| `ModuleDefMD` | [src/DotNet/ModuleDefMD.cs]() | High-level module using TablesStream |
| `StringsStream` | Referenced in ModuleDefMD | Reads #Strings heap |
| `BlobStream` | Referenced in ModuleDefMD | Reads #Blob heap |
| `GuidStream` | Referenced in ModuleDefMD | Reads #GUID heap |
| `USStream` | Referenced in ModuleDefMD | Reads #US heap |

---

# Page: Type and Member Definitions

# Type and Member Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



## Purpose and Scope

This section covers the core metadata definition classes that represent types and their members in dnlib's in-memory object model. These classes (`TypeDef`, `MethodDef`, `FieldDef`, `PropertyDef`, `EventDef`, `GenericParam`) provide a high-level representation of .NET metadata table rows and are central to reading and manipulating assemblies.

For information about type signatures and the type system, see [Type System](#5). For information about type and member references that point to external assemblies, see [Type References and Specifications](#5.2) and [Member References](#5.3).

## Overview

Type and member definition classes are the primary representation of actual .NET code elements in memory. Each definition class corresponds to a metadata table:

| Class | Table | Purpose |
|-------|-------|---------|
| `TypeDef` | TypeDef | Represents a type (class, interface, struct, enum, delegate) |
| `MethodDef` | Method | Represents a method within a type |
| `FieldDef` | Field | Represents a field within a type |
| `PropertyDef` | Property | Represents a property within a type |
| `EventDef` | Event | Represents an event within a type |
| `GenericParam` | GenericParam | Represents a generic parameter (type or method level) |

These classes are **definitions** (the actual implementation), as opposed to **references** which point to types/members in other assemblies. A `TypeDef` represents a type defined in the current module, while a `TypeRef` represents a reference to a type that might be in another assembly.

**Sources:** [src/DotNet/TypeDef.cs:14-17](), [src/DotNet/MethodDef.cs:15-18](), [src/DotNet/FieldDef.cs:13-16]()

## Definition Classes Architecture

```mermaid
graph TB
    subgraph "Abstract Base Classes"
        TypeDef["TypeDef<br/>(abstract)"]
        MethodDef["MethodDef<br/>(abstract)"]
        FieldDef["FieldDef<br/>(abstract)"]
        PropertyDef["PropertyDef<br/>(abstract)"]
        EventDef["EventDef<br/>(abstract)"]
        GenericParam["GenericParam<br/>(abstract)"]
    end
    
    subgraph "User-Created Implementations"
        TypeDefUser["TypeDefUser"]
        MethodDefUser["MethodDefUser"]
        FieldDefUser["FieldDefUser"]
        PropertyDefUser["PropertyDefUser"]
        EventDefUser["EventDefUser"]
        GenericParamUser["GenericParamUser"]
    end
    
    subgraph "Metadata Implementations"
        TypeDefMD["TypeDefMD"]
        MethodDefMD["MethodDefMD"]
        FieldDefMD["FieldDefMD"]
        PropertyDefMD["PropertyDefMD"]
        EventDefMD["EventDefMD"]
        GenericParamMD["GenericParamMD"]
    end
    
    TypeDef --> TypeDefUser
    TypeDef --> TypeDefMD
    MethodDef --> MethodDefUser
    MethodDef --> MethodDefMD
    FieldDef --> FieldDefUser
    FieldDef --> FieldDefMD
    PropertyDef --> PropertyDefUser
    PropertyDef --> PropertyDefMD
    EventDef --> EventDefUser
    EventDef --> EventDefMD
    GenericParam --> GenericParamUser
    GenericParam --> GenericParamMD
```

Each definition class has two concrete implementations:
- **User classes** (`*User`): Created programmatically by the user when constructing new assemblies
- **MD classes** (`*MD`): Created when reading existing assemblies from metadata tables

**Sources:** [src/DotNet/TypeDef.cs:1861-1931](), [src/DotNet/MethodDef.cs:1409-1531]()

## Type Containment Hierarchy

```mermaid
graph TB
    Module["ModuleDef"]
    TypeDef["TypeDef"]
    NestedType["Nested TypeDef"]
    MethodDef["MethodDef"]
    FieldDef["FieldDef"]
    PropertyDef["PropertyDef"]
    EventDef["EventDef"]
    ParamDef["ParamDef"]
    GenericParamType["GenericParam<br/>(Type-level)"]
    GenericParamMethod["GenericParam<br/>(Method-level)"]
    
    Module -->|"Types"| TypeDef
    TypeDef -->|"NestedTypes"| NestedType
    TypeDef -->|"Methods"| MethodDef
    TypeDef -->|"Fields"| FieldDef
    TypeDef -->|"Properties"| PropertyDef
    TypeDef -->|"Events"| EventDef
    TypeDef -->|"GenericParameters"| GenericParamType
    MethodDef -->|"ParamDefs"| ParamDef
    MethodDef -->|"GenericParameters"| GenericParamMethod
    PropertyDef -.->|"GetMethod/SetMethod"| MethodDef
    EventDef -.->|"AddMethod/RemoveMethod"| MethodDef
```

Types contain members, and members reference back to their declaring type through the `DeclaringType` property. Properties and events are metadata constructs that reference their accessor methods.

**Sources:** [src/DotNet/TypeDef.cs:224-252](), [src/DotNet/TypeDef.cs:420-432](), [src/DotNet/TypeDef.cs:436-464]()

## Key Interfaces

All definition classes implement several common interfaces that enable metadata manipulation:

```mermaid
graph LR
    subgraph "Core Interfaces"
        IMDTokenProvider["IMDTokenProvider"]
        ICodedToken["ICodedToken"]
        IMemberRef["IMemberRef"]
        IMemberDef["IMemberDef"]
        IHasCustomAttribute["IHasCustomAttribute"]
        IFullName["IFullName"]
    end
    
    subgraph "Definition Classes"
        TypeDef["TypeDef"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
        PropertyDef["PropertyDef"]
        EventDef["EventDef"]
    end
    
    IMDTokenProvider --> ICodedToken
    ICodedToken --> IMemberRef
    IMemberRef --> IMemberDef
    
    IMemberDef -.implements.-> TypeDef
    IMemberDef -.implements.-> MethodDef
    IMemberDef -.implements.-> FieldDef
    IMemberDef -.implements.-> PropertyDef
    IMemberDef -.implements.-> EventDef
    
    IHasCustomAttribute -.implements.-> TypeDef
    IFullName -.implements.-> TypeDef
```

Key interfaces include:

- **`IMDTokenProvider`**: Provides the metadata token (`MDToken`) and row ID (`Rid`) [src/DotNet/ICodedToken.cs:11-21]()
- **`IMemberDef`**: Identifies this as a member definition (vs reference) [src/DotNet/ICodedToken.cs:777-783]()
- **`IHasCustomAttribute`**: Provides access to custom attributes [src/DotNet/ICodedToken.cs:863-879]()
- **`IFullName`**: Provides the full name of the type/member [src/DotNet/ICodedToken.cs:669-680]()
- **`IMemberRef`**: Identifies what kind of member this is (type, method, field, etc.) [src/DotNet/ICodedToken.cs:710-771]()

**Sources:** [src/DotNet/TypeDef.cs:17](), [src/DotNet/MethodDef.cs:18](), [src/DotNet/ICodedToken.cs:777-792]()

## Lazy Loading Pattern

All definition classes loaded from metadata (`*MD` classes) use lazy initialization to improve performance. Properties are only loaded when first accessed:

```mermaid
graph LR
    Access["Property Access<br/>e.g., typeDef.Methods"]
    Check{"Is field<br/>initialized?"}
    Initialize["Initialize<br/>InitializeMethods()"]
    Return["Return<br/>cached value"]
    
    Access --> Check
    Check -->|No| Initialize
    Initialize --> Return
    Check -->|Yes| Return
```

This pattern is implemented using:
- Protected fields (e.g., `methods`, `fields`)
- Initialization check methods (e.g., `InitializeMethods()`)
- Virtual initialization methods that subclasses override

Example from `TypeDef`:

```
TypeDef.Methods property:
  → if (methods is null)
      InitializeMethods()
  → return methods

TypeDefMD.InitializeMethods():
  → Loads method RIDs from metadata
  → Creates LazyList<MethodDef>
```

**Sources:** [src/DotNet/TypeDef.cs:241-252](), [src/DotNet/TypeDef.cs:225-236](), [src/DotNet/MethodDef.cs:119-130]()

## TypeDef: Type Definition

`TypeDef` is the most important definition class, representing a complete type definition. Key properties:

| Property | Description |
|----------|-------------|
| `Name` | Type name (without namespace) |
| `Namespace` | Namespace containing the type |
| `Attributes` | Type attributes (visibility, layout, etc.) |
| `BaseType` | Base type (`ITypeDefOrRef`) |
| `Methods` | Collection of method definitions |
| `Fields` | Collection of field definitions |
| `Properties` | Collection of property definitions |
| `Events` | Collection of event definitions |
| `NestedTypes` | Collection of nested type definitions |
| `GenericParameters` | Generic type parameters |
| `Interfaces` | Implemented interfaces |

**Helper Properties:**
- `IsValueType`: Returns true for value types
- `IsEnum`: Returns true for enums
- `IsDelegate`: Returns true for delegates
- `IsNested`: Returns true if this is a nested type

**Sources:** [src/DotNet/TypeDef.cs:150-177](), [src/DotNet/TypeDef.cs:580-665](), [src/DotNet/TypeDef.cs:668-670]()

## MethodDef: Method Definition

`MethodDef` represents a method within a type. Key properties:

| Property | Description |
|----------|-------------|
| `Name` | Method name |
| `Signature` / `MethodSig` | Method signature |
| `Attributes` | Method attributes (access, virtual, etc.) |
| `ImplAttributes` | Implementation attributes (IL, native, etc.) |
| `Parameters` | Parameter list |
| `ParamDefs` | Parameter definitions (with metadata) |
| `Body` / `MethodBody` | Method body (CIL or native) |
| `GenericParameters` | Generic method parameters |
| `Overrides` | Method overrides |
| `DeclaringType` | Type that owns this method |

**Special Methods:**
- Static constructor: `.cctor`
- Instance constructor: `.ctor`

**Helper Properties:**
- `IsStatic`, `IsVirtual`, `IsAbstract`, `IsFinal`
- `IsConstructor`, `IsStaticConstructor`, `IsInstanceConstructor`
- `HasReturnType`: Returns true if method returns a value

**Sources:** [src/DotNet/MethodDef.cs:96-114](), [src/DotNet/MethodDef.cs:390-445](), [src/DotNet/MethodDef.cs:19-20]()

## FieldDef: Field Definition

`FieldDef` represents a field within a type. Key properties:

| Property | Description |
|----------|-------------|
| `Name` | Field name |
| `Signature` / `FieldSig` | Field signature |
| `Attributes` | Field attributes (access, static, etc.) |
| `FieldType` | Type of the field |
| `Constant` | Constant value (for const fields) |
| `InitialValue` | Initial value (for fields with RVA) |
| `FieldOffset` | Field offset (for explicit layout) |
| `MarshalType` | Marshal type (for P/Invoke) |

**Helper Properties:**
- `IsStatic`, `IsInitOnly` (readonly), `IsLiteral` (const)
- `HasConstant`, `HasFieldRVA`

**Sources:** [src/DotNet/FieldDef.cs:87-113](), [src/DotNet/FieldDef.cs:407-465]()

## PropertyDef and EventDef

### PropertyDef

Properties are metadata-only constructs that group getter and setter methods:

| Property | Description |
|----------|-------------|
| `Name` | Property name |
| `Type` / `PropertySig` | Property signature |
| `GetMethod` | First getter method |
| `SetMethod` | First setter method |
| `GetMethods` | All getter methods |
| `SetMethods` | All setter methods |
| `OtherMethods` | Other associated methods |

**Sources:** [src/DotNet/PropertyDef.cs:43-72](), [src/DotNet/PropertyDef.cs:156-226]()

### EventDef

Events are also metadata-only constructs that group event methods:

| Property | Description |
|----------|-------------|
| `Name` | Event name |
| `EventType` | Event type (delegate type) |
| `AddMethod` | Add accessor method |
| `RemoveMethod` | Remove accessor method |
| `InvokeMethod` | Invoke method (rarely used) |
| `OtherMethods` | Other associated methods |

**Sources:** [src/DotNet/EventDef.cs:40-68](), [src/DotNet/EventDef.cs:111-165]()

## GenericParam: Generic Parameters

`GenericParam` represents generic type or method parameters (e.g., `T` in `List<T>`):

| Property | Description |
|----------|-------------|
| `Name` | Parameter name (e.g., "T") |
| `Number` | Parameter position (0, 1, 2, ...) |
| `Owner` | Owning type or method (`ITypeOrMethodDef`) |
| `Flags` | Generic parameter attributes |
| `GenericParamConstraints` | Type constraints |

**Key Properties:**
- `DeclaringType`: Returns owner if it's a `TypeDef`
- `DeclaringMethod`: Returns owner if it's a `MethodDef`
- `IsCovariant`, `IsContravariant`: Variance flags
- `HasReferenceTypeConstraint`, `HasNotNullableValueTypeConstraint`: Constraint flags

**Sources:** [src/DotNet/GenericParam.cs:34-97](), [src/DotNet/GenericParam.cs:102-159]()

## Custom Attributes and Debug Information

All definition classes support custom attributes and custom debug information:

```mermaid
graph LR
    DefClass["Definition Class<br/>(TypeDef, MethodDef, etc.)"]
    CustomAttr["CustomAttributeCollection"]
    DebugInfo["IList&lt;PdbCustomDebugInfo&gt;"]
    
    DefClass -->|"CustomAttributes"| CustomAttr
    DefClass -->|"CustomDebugInfos"| DebugInfo
```

- **`CustomAttributes`**: Collection of custom attributes (from `[Attribute]` syntax)
- **`CustomDebugInfos`**: Collection of custom debug information from PDB files
- Both use lazy initialization when loaded from metadata

**Sources:** [src/DotNet/TypeDef.cs:466-505](), [src/DotNet/MethodDef.cs:269-303]()

## Creating New Definitions

To create new types and members programmatically, use the `*User` classes:

**Creating a TypeDef:**
```
var typeDef = new TypeDefUser("MyNamespace", "MyClass", 
    module.CorLibTypes.Object.TypeDefOrRef);
typeDef.Attributes = TypeAttributes.Public | TypeAttributes.Class;
```

**Creating a MethodDef:**
```
var method = new MethodDefUser("MyMethod", 
    MethodSig.CreateInstance(module.CorLibTypes.Void),
    MethodImplAttributes.IL,
    MethodAttributes.Public);
typeDef.Methods.Add(method);
```

**Creating a FieldDef:**
```
var field = new FieldDefUser("myField",
    new FieldSig(module.CorLibTypes.Int32),
    FieldAttributes.Private);
typeDef.Fields.Add(field);
```

**Sources:** [src/DotNet/TypeDef.cs:1861-1931](), [src/DotNet/MethodDef.cs:1409-1471](), [src/DotNet/FieldDef.cs:706-741]()

## Member Resolution

`TypeDef` provides methods to find members by name and signature:

| Method | Purpose |
|--------|---------|
| `FindMethod(name, sig)` | Finds method by name and signature |
| `FindMethods(name)` | Finds all methods with given name |
| `FindField(name, sig)` | Finds field by name and signature |
| `FindProperty(name)` | Finds property by name |
| `FindEvent(name)` | Finds event by name |
| `FindStaticConstructor()` | Finds `.cctor` method |
| `FindDefaultConstructor()` | Finds parameterless `.ctor` |

These methods respect access modifiers and private scope rules. They support signature comparison options through `SigComparerOptions`.

**Sources:** [src/DotNet/TypeDef.cs:962-1004](), [src/DotNet/TypeDef.cs:1126-1191]()

## Thread Safety

When compiled with `THREAD_SAFE`, all definition classes use read-write locks to protect lazy-initialized fields. This ensures thread-safe access when multiple threads read metadata concurrently.

```csharp
#if THREAD_SAFE
    readonly Lock theLock = Lock.Create();
#endif
```

Lock acquisition happens before checking initialization state and is released after initialization completes.

**Sources:** [src/DotNet/TypeDef.cs:23-25](), [src/DotNet/MethodDef.cs:27-29]()

## Summary

Type and member definition classes form the core of dnlib's in-memory metadata representation:

- **TypeDef** contains all members of a type
- **MethodDef** represents methods with optional CIL bodies
- **FieldDef** represents fields with optional constant values
- **PropertyDef** and **EventDef** are metadata constructs that reference methods
- **GenericParam** represents generic type/method parameters
- All classes use lazy loading for performance
- `*User` classes are for programmatic creation, `*MD` classes are for metadata reading

For detailed information on each class, see the child pages: [TypeDef: Type Definitions](#4.1), [MethodDef: Method Definitions](#4.2), [FieldDef, PropertyDef, and EventDef](#4.3), and [Generic Parameters and Custom Attributes](#4.4).

---

# Page: TypeDef: Type Definitions

# TypeDef: Type Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



## Purpose and Scope

This document describes the `TypeDef` class, which represents a type definition in a .NET assembly. A `TypeDef` is the actual definition of a type (class, struct, interface, enum, or delegate), as opposed to a type reference (`TypeRef`) or type specification (`TypeSpec`). 

For information about type references and resolving types across assemblies, see **Type References and Specifications** ([#5.2](#5.2)). For information about type signatures and the type system, see **Type Signatures (TypeSig Hierarchy)** ([#5.1](#5.1)).

**Sources:** [src/DotNet/TypeDef.cs:1-100]()

---

## TypeDef Class Overview

`TypeDef` is an abstract base class that represents a row in the TypeDef metadata table. It serves as the central representation of all user-defined types in a .NET module.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Base Class** | Abstract class with concrete implementations `TypeDefMD` (for loaded modules) and `TypeDefUser` (for user-created types) |
| **Table** | TypeDef table (Table.TypeDef) |
| **Interfaces** | `ITypeDefOrRef`, `IHasCustomAttribute`, `IHasDeclSecurity`, `IMemberRefParent`, `ITypeOrMethodDef`, and others |
| **RID** | Each TypeDef has a unique row identifier (RID) within its module |

**Sources:** [src/DotNet/TypeDef.cs:14-50]()

---

## TypeDef Structure and Relationships

```mermaid
graph TB
    TypeDef["TypeDef<br/>The actual type definition"]
    
    subgraph "Core Properties"
        Name["Name<br/>UTF8String"]
        Namespace["Namespace<br/>UTF8String"]
        Attributes["Attributes<br/>TypeAttributes flags"]
        BaseType["BaseType<br/>ITypeDefOrRef"]
    end
    
    subgraph "Member Collections"
        Fields["Fields<br/>IList&lt;FieldDef&gt;"]
        Methods["Methods<br/>IList&lt;MethodDef&gt;"]
        Properties["Properties<br/>IList&lt;PropertyDef&gt;"]
        Events["Events<br/>IList&lt;EventDef&gt;"]
    end
    
    subgraph "Type Relationships"
        Interfaces["Interfaces<br/>IList&lt;InterfaceImpl&gt;"]
        NestedTypes["NestedTypes<br/>IList&lt;TypeDef&gt;"]
        DeclaringType["DeclaringType<br/>TypeDef (if nested)"]
    end
    
    subgraph "Generics"
        GenericParameters["GenericParameters<br/>IList&lt;GenericParam&gt;"]
    end
    
    subgraph "Metadata"
        CustomAttributes["CustomAttributes<br/>CustomAttributeCollection"]
        DeclSecurities["DeclSecurities<br/>IList&lt;DeclSecurity&gt;"]
        ClassLayout["ClassLayout<br/>PackingSize + ClassSize"]
    end
    
    TypeDef --> Name
    TypeDef --> Namespace
    TypeDef --> Attributes
    TypeDef --> BaseType
    TypeDef --> Fields
    TypeDef --> Methods
    TypeDef --> Properties
    TypeDef --> Events
    TypeDef --> Interfaces
    TypeDef --> NestedTypes
    TypeDef --> DeclaringType
    TypeDef --> GenericParameters
    TypeDef --> CustomAttributes
    TypeDef --> DeclSecurities
    TypeDef --> ClassLayout
```

**Sources:** [src/DotNet/TypeDef.cs:150-580]()

---

## Core Properties

### Name and Namespace

The `Name` and `Namespace` properties uniquely identify a type within a module. Both are `UTF8String` instances.

```csharp
// From TypeDef.cs
public UTF8String Name { get; set; }
public UTF8String Namespace { get; set; }
```

The full name is constructed as `Namespace.Name` (or just `Name` if namespace is empty). For nested types, the full name includes the declaring type: `DeclaringType.Name+NestedType.Name`.

**Sources:** [src/DotNet/TypeDef.cs:159-176]()

### FullName Properties

| Property | Description | Example |
|----------|-------------|---------|
| `FullName` | Full name including namespace and nesting | `System.Collections.Generic.List<T>+Enumerator` |
| `ReflectionName` | Name in reflection format | `System.Collections.Generic.List`1+Enumerator` |
| `ReflectionFullName` | Full reflection format name | `System.Collections.Generic.List`1+Enumerator` |
| `AssemblyQualifiedName` | Full name with assembly information | `System.String, mscorlib, Version=4.0.0.0...` |

**Sources:** [src/DotNet/TypeDef.cs:58-73]()

### TypeAttributes

The `Attributes` property contains flags that control type visibility, layout, semantics, and other characteristics:

```mermaid
graph LR
    TypeAttributes["TypeAttributes (flags)"]
    
    TypeAttributes --> Visibility["Visibility<br/>NotPublic, Public,<br/>NestedPublic, etc."]
    TypeAttributes --> Layout["Layout<br/>AutoLayout,<br/>SequentialLayout,<br/>ExplicitLayout"]
    TypeAttributes --> Semantics["Class Semantics<br/>Class, Interface"]
    TypeAttributes --> Modifiers["Modifiers<br/>Abstract, Sealed,<br/>SpecialName, etc."]
    TypeAttributes --> StringFormat["String Formatting<br/>AnsiClass, UnicodeClass,<br/>AutoClass"]
```

**Sources:** [src/DotNet/TypeDef.cs:151-157](), [src/DotNet/TypeDef.cs:702-843]()

---

## Type Hierarchy

### BaseType

Every type (except `System.Object` and interfaces) has a base type specified by the `BaseType` property:

```csharp
public ITypeDefOrRef BaseType { get; set; }
```

The base type can be:
- A `TypeDef` (for types in the same module)
- A `TypeRef` (for types in other modules)
- A `TypeSpec` (for generic instantiations like `List<int>`)
- `null` (for `System.Object` and interfaces)

**Sources:** [src/DotNet/TypeDef.cs:180-220]()

### Interface Implementations

Types can implement multiple interfaces through the `Interfaces` collection:

```csharp
public IList<InterfaceImpl> Interfaces { get; }
```

Each `InterfaceImpl` represents a single interface implementation and can have custom attributes.

**Sources:** [src/DotNet/TypeDef.cs:269-282]()

### Type Classification Helpers

TypeDef provides several helper properties to classify types:

| Property | Description | Detection Logic |
|----------|-------------|-----------------|
| `IsValueType` | Returns `true` for value types | Derives from `System.ValueType` (but not `System.Enum`) |
| `IsEnum` | Returns `true` for enumerations | Derives from `System.Enum` |
| `IsDelegate` | Returns `true` for delegates | Derives from `System.MulticastDelegate` |
| `IsPrimitive` | Returns `true` for primitive types | Built-in types like `int`, `bool`, etc. |

**Sources:** [src/DotNet/TypeDef.cs:580-665]()

---

## Member Collections

### Fields

The `Fields` property contains all field definitions:

```csharp
public IList<FieldDef> Fields { get; }
```

Fields are lazily initialized and support listener notifications when modified. Each `FieldDef` has properties for name, signature, attributes, optional initial value, and field layout information.

**Sources:** [src/DotNet/TypeDef.cs:223-236]()

### Methods

The `Methods` property contains all method definitions:

```csharp
public IList<MethodDef> Methods { get; }
```

This includes:
- Regular methods
- Constructors (`.ctor` and `.cctor`)
- Property getters and setters
- Event add/remove/invoke methods

**Sources:** [src/DotNet/TypeDef.cs:238-252]()

### Properties

The `Properties` property contains property definitions:

```csharp
public IList<PropertyDef> Properties { get; }
```

Each `PropertyDef` references its getter/setter methods through the `GetMethod` and `SetMethod` properties.

**Sources:** [src/DotNet/TypeDef.cs:451-464]()

### Events

The `Events` property contains event definitions:

```csharp
public IList<EventDef> Events { get; }
```

Each `EventDef` references its add/remove/invoke methods.

**Sources:** [src/DotNet/TypeDef.cs:435-448]()

---

## Member Hierarchy Diagram

```mermaid
graph TB
    TypeDef["TypeDef<br/>'MyClass'"]
    
    Field1["FieldDef<br/>'_field1'"]
    Field2["FieldDef<br/>'_field2'"]
    
    Method1["MethodDef<br/>'.ctor'"]
    Method2["MethodDef<br/>'MyMethod'"]
    Method3["MethodDef<br/>'get_Property'"]
    Method4["MethodDef<br/>'set_Property'"]
    Method5["MethodDef<br/>'add_Event'"]
    Method6["MethodDef<br/>'remove_Event'"]
    
    Property["PropertyDef<br/>'Property'"]
    Event["EventDef<br/>'Event'"]
    
    TypeDef --> Field1
    TypeDef --> Field2
    TypeDef --> Method1
    TypeDef --> Method2
    TypeDef --> Method3
    TypeDef --> Method4
    TypeDef --> Method5
    TypeDef --> Method6
    TypeDef --> Property
    TypeDef --> Event
    
    Property -.references.-> Method3
    Property -.references.-> Method4
    Event -.references.-> Method5
    Event -.references.-> Method6
```

**Sources:** [src/DotNet/TypeDef.cs:223-464]()

---

## Nested Types

Types can contain nested types through the `NestedTypes` property:

```csharp
public IList<TypeDef> NestedTypes { get; }
```

Nested types have a `DeclaringType` property that references their parent type. The relationship is bidirectional - when you add a type to `NestedTypes`, its `DeclaringType` is automatically set.

```csharp
// From TypeDef.cs
public TypeDef DeclaringType { get; set; }
```

Top-level types (non-nested) have `DeclaringType` set to `null` and are contained in the module's `Types` collection.

**Sources:** [src/DotNet/TypeDef.cs:418-432](), [src/DotNet/TypeDef.cs:349-416]()

---

## Generic Parameters

Generic types have type parameters defined in the `GenericParameters` collection:

```csharp
public IList<GenericParam> GenericParameters { get; }
```

Each `GenericParam` has:
- `Number`: The parameter index
- `Name`: The parameter name (e.g., "T", "TKey")
- `Flags`: Variance and constraint flags
- `GenericParamConstraints`: Type constraints

Example: `List<T>` has one generic parameter named "T".

**Sources:** [src/DotNet/TypeDef.cs:254-266]()

---

## Visibility and Access Modifiers

### Visibility

TypeDef provides properties to get/set and check visibility:

```csharp
public TypeAttributes Visibility { get; set; }
```

| Property | Description | Applies To |
|----------|-------------|------------|
| `IsNotPublic` | Not accessible outside assembly | Top-level types |
| `IsPublic` | Accessible outside assembly | Top-level types |
| `IsNestedPublic` | Public nested type | Nested types |
| `IsNestedPrivate` | Private nested type | Nested types |
| `IsNestedFamily` | Protected nested type | Nested types |
| `IsNestedAssembly` | Internal nested type | Nested types |
| `IsNestedFamilyAndAssembly` | Protected internal | Nested types |
| `IsNestedFamilyOrAssembly` | Protected or internal | Nested types |

**Sources:** [src/DotNet/TypeDef.cs:702-748]()

### Common Modifiers

```csharp
public bool IsSealed { get; set; }
public bool IsAbstract { get; set; }
public bool IsSerializable { get; set; }
public bool IsBeforeFieldInit { get; set; }
public bool IsSpecialName { get; set; }
public bool IsImport { get; set; }
```

**Sources:** [src/DotNet/TypeDef.cs:844-984]()

---

## Class Layout

For types with explicit layout (`IsExplicitLayout`), the `ClassLayout` property specifies packing and size:

```csharp
public ClassLayout ClassLayout { get; set; }
```

Convenience properties:
- `PackingSize`: Field alignment (1, 2, 4, 8, 16, etc.)
- `ClassSize`: Total size of the type in bytes

```csharp
public ushort PackingSize { get; set; }
public uint ClassSize { get; set; }
```

**Sources:** [src/DotNet/TypeDef.cs:298-344](), [src/DotNet/TypeDef.cs:542-577]()

---

## Finding Members

TypeDef provides methods to search for members by name and signature:

### Finding Fields

```csharp
public FieldDef FindField(UTF8String name)
public FieldDef FindField(UTF8String name, FieldSig sig)
```

**Sources:** [src/DotNet/TypeDef.cs:986-1031]()

### Finding Methods

```csharp
public MethodDef FindMethod(UTF8String name)
public MethodDef FindMethod(UTF8String name, MethodSig sig)
public IEnumerable<MethodDef> FindMethods(UTF8String name)
```

Special method finders:
```csharp
public MethodDef FindConstructor()        // Finds instance constructor
public MethodDef FindStaticConstructor()  // Finds .cctor
public MethodDef FindDefaultConstructor() // Finds parameterless .ctor
```

**Sources:** [src/DotNet/TypeDef.cs:1033-1301]()

### Finding Properties and Events

```csharp
public PropertyDef FindProperty(UTF8String name)
public PropertyDef FindProperty(UTF8String name, PropertySig sig)

public EventDef FindEvent(UTF8String name)
```

**Sources:** [src/DotNet/TypeDef.cs:1303-1381]()

---

## Module and Assembly Context

### Module Property

Every TypeDef belongs to a module:

```csharp
public ModuleDef Module { get; }
```

This property navigates up through nested types to find the top-level type's module.

### Definition Assembly

```csharp
public IAssembly DefinitionAssembly { get; }
```

Returns the assembly containing this type's module.

**Sources:** [src/DotNet/TypeDef.cs:89-132]()

---

## Loading and Resolving TypeDefs

### From ModuleDefMD

When loading a module, TypeDefs are created lazily:

```mermaid
graph TB
    ModuleDefMD["ModuleDefMD"]
    TablesStream["TablesStream<br/>Metadata tables"]
    TypeDefTable["TypeDef Table<br/>64 rows"]
    
    SimpleLazyList["SimpleLazyList&lt;TypeDefMD&gt;<br/>Lazy loading wrapper"]
    TypeDefMD["TypeDefMD instances<br/>Created on-demand"]
    
    InitTypes["InitializeTypes()<br/>Called when Types accessed"]
    NonNestedList["GetNonNestedClassRidList()<br/>Filter top-level types"]
    
    ModuleDefMD --> TablesStream
    TablesStream --> TypeDefTable
    TypeDefTable --> SimpleLazyList
    SimpleLazyList --> TypeDefMD
    
    ModuleDefMD --> InitTypes
    InitTypes --> NonNestedList
    NonNestedList --> SimpleLazyList
```

**Sources:** [src/DotNet/ModuleDefMD.cs:107-111](), [src/DotNet/ModuleDefMD.cs:506-538]()

### Resolving by RID

```csharp
public TypeDef ResolveTypeDef(uint rid)
```

Resolves a TypeDef by its row ID (1-based index).

**Sources:** [src/DotNet/ModuleDefMD.cs:718-723]()

### Type Resolution

TypeRefs can be resolved to TypeDefs:

```csharp
TypeRef typeRef = ...;
TypeDef typeDef = typeRef.Resolve();  // May return null
```

**Sources:** [src/DotNet/ICodedToken.cs:419-445]()

---

## TypeDef Implementations

```mermaid
graph TB
    TypeDef["TypeDef<br/>Abstract base class"]
    
    TypeDefMD["TypeDefMD<br/>Loaded from metadata"]
    TypeDefUser["TypeDefUser<br/>User-created"]
    
    TypeDef --> TypeDefMD
    TypeDef --> TypeDefUser
    
    Properties1["Lazy-initialized from<br/>metadata tables"]
    Properties2["Directly set by user"]
    
    TypeDefMD --> Properties1
    TypeDefUser --> Properties2
    
    ModuleDefMD["ModuleDefMD.ResolveTypeDef()"]
    UserCode["User code:<br/>new TypeDefUser()"]
    
    ModuleDefMD --> TypeDefMD
    UserCode --> TypeDefUser
```

### TypeDefMD

Created when loading an existing module. Properties are lazily loaded from metadata tables:
- `BaseType`: Read from Extends column
- `Fields`: Read from FieldList column  
- `Methods`: Read from MethodList column
- `Interfaces`: Read from InterfaceImpl table
- Etc.

**Sources:** [src/DotNet/ModuleDefMD.cs:510-511]()

### TypeDefUser

Created by user code when building a new module. All properties must be explicitly set.

---

## Custom Attributes and Security

### Custom Attributes

```csharp
public CustomAttributeCollection CustomAttributes { get; }
```

Contains all custom attributes applied to the type.

**Sources:** [src/DotNet/TypeDef.cs:467-480]()

### Declarative Security

```csharp
public IList<DeclSecurity> DeclSecurities { get; }
```

Contains declarative security attributes (permissions, demands, etc.).

**Sources:** [src/DotNet/TypeDef.cs:284-296]()

### Custom Debug Information

```csharp
public IList<PdbCustomDebugInfo> CustomDebugInfos { get; }
```

Contains PDB-related custom debug information.

**Sources:** [src/DotNet/TypeDef.cs:491-505]()

---

## Common Usage Patterns

### Creating a New Type

```csharp
var module = ModuleDefUser.Load("MyAssembly.dll");

// Create new type
var typeDef = new TypeDefUser("MyNamespace", "MyClass");
typeDef.Attributes = TypeAttributes.Public | TypeAttributes.Class;
typeDef.BaseType = module.CorLibTypes.Object.TypeDefOrRef;

// Add to module
module.Types.Add(typeDef);
```

### Adding Members

```csharp
// Add field
var field = new FieldDefUser("_myField", 
    new FieldSig(module.CorLibTypes.Int32));
field.Attributes = FieldAttributes.Private;
typeDef.Fields.Add(field);

// Add method
var method = new MethodDefUser("MyMethod",
    MethodSig.CreateInstance(module.CorLibTypes.Void));
method.Attributes = MethodAttributes.Public;
typeDef.Methods.Add(method);
```

### Finding a Type

```csharp
// In same module
TypeDef typeDef = module.Find("System.Console", false);

// Resolve from TypeRef
TypeRef typeRef = ...;
TypeDef resolved = typeRef.Resolve();
```

**Sources:** [src/DotNet/ModuleDef.cs:1069-1242]()

---

## Listener Pattern

TypeDef implements listener interfaces to track changes to member collections:

```csharp
public interface IListListener<T>
{
    void OnLazyAdd(int index, ref T value);
    void OnAdd(int index, T value);
    void OnRemove(int index, T value);
    void OnResize(int index);
    void OnClear();
}
```

When fields, methods, or nested types are added/removed, the TypeDef is notified to maintain consistency (e.g., setting `DeclaringType` automatically).

**Sources:** [src/DotNet/TypeDef.cs:17](), [src/DotNet/TypeDef.cs:1383-1512]()

---

## Thread Safety

When compiled with `THREAD_SAFE` defined, TypeDef uses locks to protect lazy-initialized properties. This ensures thread-safe access when multiple threads read the same module.

**Sources:** [src/DotNet/TypeDef.cs:23-25]()

---

## Important Properties Reference Table

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `UTF8String` | Simple type name |
| `Namespace` | `UTF8String` | Namespace of the type |
| `FullName` | `string` | Fully qualified name |
| `Module` | `ModuleDef` | Owning module |
| `DeclaringType` | `TypeDef` | Parent type (if nested) |
| `BaseType` | `ITypeDefOrRef` | Base class/interface |
| `Attributes` | `TypeAttributes` | Type attributes flags |
| `Fields` | `IList<FieldDef>` | All fields |
| `Methods` | `IList<MethodDef>` | All methods |
| `Properties` | `IList<PropertyDef>` | All properties |
| `Events` | `IList<EventDef>` | All events |
| `NestedTypes` | `IList<TypeDef>` | Nested types |
| `GenericParameters` | `IList<GenericParam>` | Generic type parameters |
| `Interfaces` | `IList<InterfaceImpl>` | Implemented interfaces |
| `ClassLayout` | `ClassLayout` | Explicit layout info |
| `CustomAttributes` | `CustomAttributeCollection` | Custom attributes |

**Sources:** [src/DotNet/TypeDef.cs:14-506]()

---

# Page: MethodDef: Method Definitions

# MethodDef: Method Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



This page provides a complete reference for the `MethodDef` class, which represents method definitions in .NET assemblies. A `MethodDef` instance corresponds to a row in the Method metadata table and contains all information about a method including its signature, parameters, body (CIL instructions), generic parameters, attributes, and PInvoke information.

For information about method references (as opposed to definitions), see [Member References](#5.3). For details about method signatures and calling conventions, see [Member References](#5.3). For information about CIL instructions and method body manipulation, see [CIL Instructions](#8.3).

---

## Class Overview

`MethodDef` is an abstract base class representing a method definition in a .NET assembly. It inherits from multiple interfaces and is part of the core metadata type system.

**Diagram: MethodDef Class Structure**

```mermaid
graph TB
    MethodDef["MethodDef<br/>(abstract base)"]
    MethodDefMD["MethodDefMD<br/>(loaded from metadata)"]
    MethodDefUser["MethodDefUser<br/>(user-created)"]
    
    MethodDef --> MethodDefMD
    MethodDef --> MethodDefUser
    
    IMethodDefOrRef["IMethodDefOrRef"]
    IMemberDef["IMemberDef"]
    IMemberForwarded["IMemberForwarded"]
    IManagedEntryPoint["IManagedEntryPoint"]
    IHasCustomAttribute["IHasCustomAttribute"]
    IHasDeclSecurity["IHasDeclSecurity"]
    ITypeOrMethodDef["ITypeOrMethodDef"]
    
    MethodDef -.implements.-> IMethodDefOrRef
    MethodDef -.implements.-> IMemberDef
    MethodDef -.implements.-> IMemberForwarded
    MethodDef -.implements.-> IManagedEntryPoint
    MethodDef -.implements.-> IHasCustomAttribute
    MethodDef -.implements.-> IHasDeclSecurity
    MethodDef -.implements.-> ITypeOrMethodDef
    
    TypeDef["TypeDef<br/>(owner)"]
    MethodBody["MethodBody"]
    CilBody["CilBody"]
    NativeBody["NativeBody"]
    
    TypeDef --> MethodDef
    MethodDef --> MethodBody
    MethodBody --> CilBody
    MethodBody --> NativeBody
```

**Sources:** [src/DotNet/MethodDef.cs:18](), [src/DotNet/ICodedToken.cs:816-822]()

---

## Core Properties

`MethodDef` contains properties that correspond directly to columns in the Method metadata table, as well as additional metadata from related tables.

**Table: Core MethodDef Properties**

| Property | Type | Metadata Source | Description |
|----------|------|-----------------|-------------|
| `Rid` | `uint` | Row ID | The row identifier in the Method table |
| `MDToken` | `MDToken` | Token | Metadata token (Table.Method + Rid) |
| `RVA` | `RVA` | Method.RVA | Relative Virtual Address of method body |
| `ImplAttributes` | `MethodImplAttributes` | Method.ImplFlags | Implementation flags (IL/native, managed/unmanaged) |
| `Attributes` | `MethodAttributes` | Method.Flags | Method attributes (access, virtual, abstract, etc.) |
| `Name` | `UTF8String` | Method.Name | Method name |
| `Signature` | `CallingConventionSig` | Method.Signature | Method signature (usually `MethodSig`) |
| `DeclaringType` | `TypeDef` | Derived | The type that owns this method |

**Diagram: MethodDef Metadata Relationships**

```mermaid
graph LR
    MethodTable["Method Table<br/>(metadata)"]
    ParamTable["Param Table"]
    GenericParamTable["GenericParam Table"]
    ImplMapTable["ImplMap Table"]
    MethodImplTable["MethodImpl Table"]
    
    MethodDef["MethodDef Instance"]
    
    MethodTable -->|"RVA, ImplFlags,<br/>Flags, Name, Signature"| MethodDef
    ParamTable -->|"ParamList column"| MethodDef
    GenericParamTable -->|"Owner = method"| MethodDef
    ImplMapTable -->|"MemberForwarded"| MethodDef
    MethodImplTable -->|"MethodBody"| MethodDef
    
    MethodDef -->|"DeclaringType"| TypeDef["TypeDef"]
    MethodDef -->|"MethodBody"| BodyData["Method Body<br/>(RVA data)"]
```

**Sources:** [src/DotNet/MethodDef.cs:69-114](), [src/DotNet/MethodDef.cs:345-356]()

---

## Method Signature and Parameters

The `MethodSig` property contains the complete signature including calling convention, return type, and parameter types. The `ParamDefs` collection provides access to parameter metadata.

**Diagram: Method Signature Structure**

```mermaid
graph TB
    MethodDef["MethodDef"]
    
    Signature["Signature<br/>(CallingConventionSig)"]
    MethodSig["MethodSig<br/>(actual type)"]
    
    MethodDef --> Signature
    Signature -.cast to.-> MethodSig
    
    CallingConvention["CallingConvention<br/>(HasThis, ExplicitThis,<br/>Default/VarArg/Generic)"]
    RetType["RetType<br/>(TypeSig)"]
    Params["Params<br/>(IList&lt;TypeSig&gt;)"]
    GenParamCount["GenParamCount<br/>(uint)"]
    ParamsAfterSentinel["ParamsAfterSentinel<br/>(for varargs)"]
    
    MethodSig --> CallingConvention
    MethodSig --> RetType
    MethodSig --> Params
    MethodSig --> GenParamCount
    MethodSig --> ParamsAfterSentinel
    
    MethodDef --> ParamDefs["ParamDefs<br/>(IList&lt;ParamDef&gt;)"]
    MethodDef --> Parameters["Parameters<br/>(ParameterList)"]
    
    ParamDef1["ParamDef<br/>(parameter metadata)"]
    ParamDef2["ParamDef<br/>(attributes, name,<br/>default value)"]
    
    ParamDefs --> ParamDef1
    ParamDefs --> ParamDef2
```

**Key Properties:**

- `MethodSig` - The method signature (cast from `Signature`)
- `ReturnType` - Gets/sets the return type via `MethodSig.RetType`
- `HasReturnType` - True if return type is not `void`
- `Parameters` - `ParameterList` combining signature and parameter metadata
- `ParamDefs` - Collection of `ParamDef` instances with parameter metadata
- `HasThis` - True if method has implicit `this` parameter
- `ExplicitThis` - True if method has explicit `this` parameter
- `CallingConvention` - The calling convention (Default, VarArg, etc.)

**Sources:** [src/DotNet/MethodDef.cs:109-114](), [src/DotNet/MethodDef.cs:119-130](), [src/DotNet/MethodDef.cs:442-501](), [src/DotNet/CallingConventionSig.cs:277-328]()

---

## Method Body

A method's executable code is stored in its method body. dnlib supports two types of method bodies: `CilBody` for managed CIL code and `NativeBody` for unmanaged native code.

**Diagram: Method Body Hierarchy**

```mermaid
graph TB
    MethodDef["MethodDef"]
    
    MethodBody["MethodBody<br/>(abstract base)"]
    CilBody["CilBody"]
    NativeBody["NativeBody"]
    
    MethodDef -->|"MethodBody property"| MethodBody
    MethodDef -->|"Body property<br/>(convenience)"| CilBody
    MethodDef -->|"NativeBody property<br/>(convenience)"| NativeBody
    
    MethodBody --> CilBody
    MethodBody --> NativeBody
    
    Instructions["Instructions<br/>(IList&lt;Instruction&gt;)"]
    ExceptionHandlers["ExceptionHandlers<br/>(IList&lt;ExceptionHandler&gt;)"]
    Variables["Variables<br/>(IList&lt;Local&gt;)"]
    PdbMethod["PdbMethod<br/>(debug info)"]
    
    CilBody --> Instructions
    CilBody --> ExceptionHandlers
    CilBody --> Variables
    CilBody --> PdbMethod
    
    NativeCode["Native Code<br/>(byte[])"]
    NativeBody --> NativeCode
```

**CilBody Key Properties:**

- `Instructions` - List of CIL instructions
- `Variables` - Local variables
- `ExceptionHandlers` - Exception handling blocks (try/catch/finally/filter)
- `InitLocals` - Initialize locals to zero flag
- `MaxStack` - Maximum stack depth
- `LocalVarSigTok` - Local variable signature token
- `PdbMethod` - PDB debugging information (sequence points, scopes, etc.)

**Method Body Access:**

```
// Access method body
MethodBody methodBody = methodDef.MethodBody;
CilBody cilBody = methodDef.Body;  // Convenience property, returns MethodBody as CilBody
NativeBody nativeBody = methodDef.NativeBody;  // Returns MethodBody as NativeBody

// Free method body from memory (if CanFreeMethodBody returns true)
methodDef.FreeMethodBody();
```

**Sources:** [src/DotNet/MethodDef.cs:205-265](), [src/DotNet/MethodDef.cs:393-412]()

---

## Generic Parameters

Generic methods have generic type parameters represented by `GenericParam` instances.

**Diagram: Generic Parameters**

```mermaid
graph TB
    MethodDef["MethodDef"]
    
    GenericParameters["GenericParameters<br/>(IList&lt;GenericParam&gt;)"]
    MethodDef --> GenericParameters
    
    GenParam1["GenericParam<br/>(!!0)"]
    GenParam2["GenericParam<br/>(!!1)"]
    
    GenericParameters --> GenParam1
    GenericParameters --> GenParam2
    
    Number["Number<br/>(parameter index)"]
    Name["Name<br/>(e.g., 'T')"]
    Flags["Flags<br/>(variance, constraints)"]
    Constraints["GenericParamConstraints<br/>(type constraints)"]
    
    GenParam1 --> Number
    GenParam1 --> Name
    GenParam1 --> Flags
    GenParam1 --> Constraints
    
    MethodSig["MethodSig"]
    GenParamCount["GenParamCount<br/>(number of generic params)"]
    
    MethodDef --> MethodSig
    MethodSig --> GenParamCount
```

**Key Points:**

- `GenericParameters` - Collection of generic type parameters
- `HasGenericParameters` - True if method has generic parameters
- Generic method parameters are represented as `!!n` in IL (e.g., `!!0`, `!!1`)
- `MethodSig.GenParamCount` must match the count in `GenericParameters`
- Each `GenericParam` can have constraints (class, struct, new(), or type constraints)

**Sources:** [src/DotNet/MethodDef.cs:133-144](), [src/DotNet/MethodDef.cs:417](), [src/DotNet/MethodDef.cs:453-458](), [src/DotNet/GenericParam.cs:16-114]()

---

## Method Attributes

`MethodAttributes` controls method visibility, access, and special behaviors.

**Table: Method Attributes**

| Property | Attribute Flag | Description |
|----------|----------------|-------------|
| `Access` | `MemberAccessMask` | Method access level |
| `IsPrivateScope` / `IsCompilerControlled` | `PrivateScope` | Compiler controlled, not accessible by name |
| `IsPrivate` | `Private` | Private to declaring type |
| `IsFamilyAndAssembly` | `FamANDAssem` | Family AND assembly access |
| `IsAssembly` | `Assembly` | Assembly (internal) access |
| `IsFamily` | `Family` | Family (protected) access |
| `IsFamilyOrAssembly` | `FamORAssem` | Family OR assembly access |
| `IsPublic` | `Public` | Public access |
| `IsStatic` | `Static` | Static method |
| `IsFinal` | `Final` | Method cannot be overridden |
| `IsVirtual` | `Virtual` | Virtual method |
| `IsHideBySig` | `HideBySig` | Hide by signature (not by name) |
| `IsNewSlot` | `NewSlot` | New virtual method slot |
| `IsCheckAccessOnOverride` | `CheckAccessOnOverride` | Check access on override |
| `IsAbstract` | `Abstract` | Abstract method (no implementation) |
| `IsSpecialName` | `SpecialName` | Special name (e.g., .ctor, .cctor) |
| `IsPinvokeImpl` | `PinvokeImpl` | P/Invoke method |
| `IsUnmanagedExport` | `UnmanagedExport` | Exported to unmanaged code |
| `IsRuntimeSpecialName` | `RTSpecialName` | Runtime special name |
| `HasSecurity` | `HasSecurity` | Has security metadata |
| `IsRequireSecObject` | `RequireSecObject` | Requires security object |

**Special Method Checks:**

- `IsConstructor` - Returns true if method is `.ctor` or `.cctor`
- `IsStaticConstructor` - Checks for `.cctor` name and appropriate flags
- `IsInstanceConstructor` - Checks for `.ctor` name and appropriate flags

**Sources:** [src/DotNet/MethodDef.cs:89-94](), [src/DotNet/MethodDef.cs:585-701](), [src/DotNet/MethodDef.cs:687-711]()

---

## Method Implementation Attributes

`MethodImplAttributes` specifies how the method is implemented (IL, native, managed, etc.).

**Table: Method Implementation Attributes**

| Property | Attribute Flag | Description |
|----------|----------------|-------------|
| `CodeType` | `CodeTypeMask` | Type of code (IL, native, runtime) |
| `IsIL` | `IL` | Method body is CIL |
| `IsNative` | `Native` | Method body is native code |
| `IsOPTIL` | `OPTIL` | Method is CIL but not optimized |
| `IsRuntime` | `Runtime` | Runtime-provided implementation |
| `ManagedType` | `ManagedMask` | Managed/unmanaged flag |
| `IsUnmanaged` | `Unmanaged` | Unmanaged method |
| `IsManaged` | `Managed` | Managed method |
| `IsForwardRef` | `ForwardRef` | Forward reference |
| `IsPreserveSig` | `PreserveSig` | Preserve signature (for COM interop) |
| `IsInternalCall` | `InternalCall` | Internal runtime call |
| `IsSynchronized` | `Synchronized` | Method is synchronized |
| `IsNoInlining` | `NoInlining` | Do not inline |
| `IsAggressiveInlining` | `AggressiveInlining` | Aggressive inline hint |
| `IsNoOptimization` | `NoOptimization` | Do not optimize |
| `IsAggressiveOptimization` | `AggressiveOptimization` | Aggressive optimization hint |

**Sources:** [src/DotNet/MethodDef.cs:79-84](), [src/DotNet/MethodDef.cs:714-785]()

---

## PInvoke and ImplMap

Methods marked with `PinvokeImpl` attribute have an associated `ImplMap` that specifies unmanaged DLL import information.

**Diagram: PInvoke Structure**

```mermaid
graph TB
    MethodDef["MethodDef"]
    ImplMap["ImplMap"]
    
    MethodDef -->|"ImplMap property"| ImplMap
    MethodDef -->|"HasImplMap"| HasCheck["bool"]
    
    MappingFlags["MappingFlags<br/>(PInvokeAttributes)"]
    ImportName["ImportName<br/>(function name)"]
    ImportScope["ImportScope<br/>(ModuleRef)"]
    
    ImplMap --> MappingFlags
    ImplMap --> ImportName
    ImplMap --> ImportScope
    
    ModuleRef["ModuleRef<br/>(DLL name)"]
    ImportScope --> ModuleRef
    
    Attributes["Attributes"]
    IsPinvokeImpl["IsPinvokeImpl = true"]
    
    MethodDef --> Attributes
    Attributes -.requires.-> IsPinvokeImpl
```

**Key Properties:**

- `ImplMap` - P/Invoke mapping information
- `HasImplMap` - True if method has P/Invoke mapping
- `IsPinvokeImpl` - Attribute flag indicating P/Invoke

**ImplMap Properties:**

- `ImportName` - Name of function in unmanaged DLL
- `ImportScope` - `ModuleRef` pointing to the DLL
- `MappingFlags` - `PInvokeAttributes` (charset, calling convention, etc.)

**Sources:** [src/DotNet/MethodDef.cs:161-197](), [src/DotNet/MethodDef.cs:432]()

---

## Method Overrides

Method overrides allow explicit interface implementations and method re-implementations.

**Diagram: Method Override Structure**

```mermaid
graph TB
    MethodDef["MethodDef"]
    
    Overrides["Overrides<br/>(IList&lt;MethodOverride&gt;)"]
    MethodDef --> Overrides
    
    Override1["MethodOverride"]
    Override2["MethodOverride"]
    
    Overrides --> Override1
    Overrides --> Override2
    
    MethodBody["MethodBody<br/>(this MethodDef)"]
    MethodDeclaration["MethodDeclaration<br/>(interface/base method)"]
    
    Override1 --> MethodBody
    Override1 --> MethodDeclaration
    
    IMethodDefOrRef["IMethodDefOrRef<br/>(MemberRef or MethodDef)"]
    MethodDeclaration --> IMethodDefOrRef
```

**Usage:**

Method overrides are used for:
- Explicit interface implementations
- Re-implementing virtual methods with different signature
- Covariant return types (starting .NET 5)

**Key Points:**

- `Overrides` - Collection of `MethodOverride` instances
- `HasOverrides` - True if method has explicit overrides
- Each `MethodOverride` links this method to the method it overrides
- The overridden method is typically an interface method or virtual base method

**Sources:** [src/DotNet/MethodDef.cs:308-319](), [src/DotNet/MethodDef.cs:427]()

---

## Method Semantics

Methods can be associated with properties and events through semantic attributes.

**Table: Method Semantics**

| Property | Semantic Flag | Description |
|----------|---------------|-------------|
| `SemanticsAttributes` | - | Combined semantics flags |
| `IsSetter` | `Setter` | Property setter method |
| `IsGetter` | `Getter` | Property getter method |
| `IsOther` | `Other` | Other property/event method |
| `IsAddOn` | `AddOn` | Event add method |
| `IsRemoveOn` | `RemoveOn` | Event remove method |
| `IsFire` | `Fire` | Event fire/raise method |

**Note:** When you add or remove a method from a property or event, you must manually update `SemanticsAttributes` to keep the flags in sync.

**Sources:** [src/DotNet/MethodDef.cs:508-536](), [src/DotNet/MethodDef.cs:788-832]()

---

## Custom Attributes and Security

Methods can have custom attributes and declarative security permissions.

**Diagram: Attributes and Security**

```mermaid
graph TB
    MethodDef["MethodDef"]
    
    CustomAttributes["CustomAttributes<br/>(CustomAttributeCollection)"]
    DeclSecurities["DeclSecurities<br/>(IList&lt;DeclSecurity&gt;)"]
    CustomDebugInfos["CustomDebugInfos<br/>(IList&lt;PdbCustomDebugInfo&gt;)"]
    
    MethodDef --> CustomAttributes
    MethodDef --> DeclSecurities
    MethodDef --> CustomDebugInfos
    
    CustomAttribute["CustomAttribute"]
    CustomAttributes --> CustomAttribute
    
    Constructor["Constructor<br/>(ICustomAttributeType)"]
    ConstructorArguments["ConstructorArguments"]
    NamedArguments["NamedArguments"]
    
    CustomAttribute --> Constructor
    CustomAttribute --> ConstructorArguments
    CustomAttribute --> NamedArguments
    
    DeclSecurity["DeclSecurity"]
    DeclSecurities --> DeclSecurity
    
    Action["Action<br/>(SecurityAction)"]
    SecurityAttributes["SecurityAttributes"]
    
    DeclSecurity --> Action
    DeclSecurity --> SecurityAttributes
```

**Key Properties:**

- `CustomAttributes` - Collection of custom attributes applied to method
- `HasCustomAttributes` - True if method has custom attributes
- `DeclSecurities` - Declarative security permissions
- `HasDeclSecurities` - True if method has security declarations
- `HasSecurity` - Attribute flag indicating security metadata
- `CustomDebugInfos` - Custom debug information from PDB

**Sources:** [src/DotNet/MethodDef.cs:270-281](), [src/DotNet/MethodDef.cs:147-158](), [src/DotNet/MethodDef.cs:292-303](), [src/DotNet/MethodDef.cs:332-335]()

---

## Export Information

Methods can be exported to unmanaged code using the `MethodExportInfo` property.

**Export Properties:**

- `ExportInfo` - Gets/sets `MethodExportInfo` for exported methods
- `IsUnmanagedExport` - Attribute flag indicating method is exported
- `ExportInfo.Ordinal` - Export ordinal number (optional)
- `ExportInfo.Name` - Export name (defaults to method name if null)

**Requirements for Exported Methods:**

1. Assembly platform must be x86, x64, IA-64, or ARM (not AnyCPU)
2. File must be a DLL (not EXE)
3. `IL Only` flag must be cleared in COR20 header
4. Method should not be generic
5. Calling convention should be set via optional modifier (cdecl, stdcall, etc.)
6. Maximum 65536 methods can be exported

**Sources:** [src/DotNet/MethodDef.cs:324-329](), [README.md:189-228]()

---

## Finding Methods in TypeDef

The `TypeDef` class provides several methods for finding methods by name or signature.

**Table: TypeDef Method Finding Operations**

| Method | Description |
|--------|-------------|
| `FindMethod(name, sig)` | Find method by name and signature |
| `FindMethod(name)` | Find first method by name |
| `FindMethods(name)` | Find all methods with given name |
| `FindStaticConstructor()` | Find `.cctor` method |
| `FindOrCreateStaticConstructor()` | Find or create `.cctor` |
| `FindInstanceConstructors()` | Find all `.ctor` methods |
| `FindConstructors()` | Find all constructors (static and instance) |
| `FindDefaultConstructor()` | Find parameterless constructor |

**Signature Comparison Options:**

When finding methods by signature, you can pass `SigComparerOptions`:
- `DontCompareReturnType` - Ignore return type differences
- `PrivateScopeMethodIsComparable` - Include private scope methods
- `PrivateScopeFieldIsComparable` - Include private scope fields
- Various type comparison options

**Example:**

```
TypeDef typeDef = ...;

// Find by name and signature
MethodSig sig = MethodSig.CreateStatic(module.CorLibTypes.Void);
MethodDef method = typeDef.FindMethod("MyMethod", sig);

// Find static constructor
MethodDef cctor = typeDef.FindStaticConstructor();

// Find or create static constructor
MethodDef cctor2 = typeDef.FindOrCreateStaticConstructor();
```

**Sources:** [src/DotNet/TypeDef.cs:962-1123]()

---

## Creating Methods

Methods are created using the `MethodDefUser` class and added to a `TypeDef`.

**Example: Creating a Simple Method**

```
// Create method signature
ModuleDef module = ...;
MethodSig sig = MethodSig.CreateStatic(module.CorLibTypes.Void, module.CorLibTypes.Int32);

// Create method
MethodDefUser method = new MethodDefUser(
    "MyMethod",
    sig,
    MethodImplAttributes.IL | MethodImplAttributes.Managed,
    MethodAttributes.Public | MethodAttributes.Static
);

// Create method body
CilBody body = new CilBody();
body.Instructions.Add(OpCodes.Ret.ToInstruction());
method.Body = body;

// Add to type
TypeDef typeDef = ...;
typeDef.Methods.Add(method);
```

**Example: Creating a Constructor**

```
// Create instance constructor signature
MethodSig ctorSig = MethodSig.CreateInstance(
    module.CorLibTypes.Void,
    module.CorLibTypes.Int32  // one parameter
);

// Create constructor method
MethodDefUser ctor = new MethodDefUser(
    ".ctor",  // Constructor name
    ctorSig,
    MethodImplAttributes.IL | MethodImplAttributes.Managed,
    MethodAttributes.Public | MethodAttributes.HideBySig | 
    MethodAttributes.SpecialName | MethodAttributes.RTSpecialName
);

// Create body (must call base constructor for classes)
CilBody ctorBody = new CilBody();
ctorBody.Instructions.Add(OpCodes.Ldarg_0.ToInstruction());
// ... call base constructor ...
ctorBody.Instructions.Add(OpCodes.Ret.ToInstruction());
ctor.Body = ctorBody;

typeDef.Methods.Add(ctor);
```

**Example: Creating a Generic Method**

```
// Create generic method signature
MethodSig genericSig = MethodSig.CreateStatic(module.CorLibTypes.Void);
genericSig.GenParamCount = 1;  // One generic parameter

MethodDefUser genericMethod = new MethodDefUser(
    "GenericMethod",
    genericSig,
    MethodImplAttributes.IL | MethodImplAttributes.Managed,
    MethodAttributes.Public | MethodAttributes.Static
);

// Add generic parameter
GenericParamUser genParam = new GenericParamUser(0, GenericParamAttributes.NonVariant, "T");
genericMethod.GenericParameters.Add(genParam);

typeDef.Methods.Add(genericMethod);
```

**Sources:** [src/DotNet/MethodDef.cs:845-1006](), [README.md:269-287]()

---

## MethodDefMD vs MethodDefUser

**MethodDefMD:**
- Internal class created when reading assemblies
- Lazy-loads data from metadata tables
- Has `OrigRid` property for original row ID
- Automatically resolves references to related metadata

**MethodDefUser:**
- Public class for user-created methods
- All properties must be explicitly initialized
- Used when modifying or creating assemblies
- Provides full control over all method properties

**Sources:** [src/DotNet/MethodDef.cs:845-1006]()

---

## Method Relationships

**Diagram: MethodDef Relationships**

```mermaid
graph TB
    TypeDef["TypeDef<br/>(owner)"]
    MethodDef["MethodDef"]
    
    TypeDef -->|"Methods collection"| MethodDef
    MethodDef -->|"DeclaringType"| TypeDef
    
    ModuleDef["ModuleDef"]
    TypeDef --> ModuleDef
    
    ParamDef["ParamDef<br/>(parameters)"]
    GenericParam["GenericParam<br/>(type parameters)"]
    MethodOverride["MethodOverride<br/>(overrides)"]
    CustomAttribute["CustomAttribute"]
    DeclSecurity["DeclSecurity"]
    ImplMap["ImplMap<br/>(PInvoke)"]
    
    MethodDef --> ParamDef
    MethodDef --> GenericParam
    MethodDef --> MethodOverride
    MethodDef --> CustomAttribute
    MethodDef --> DeclSecurity
    MethodDef --> ImplMap
    
    MethodBody["MethodBody"]
    CilBody["CilBody"]
    Instruction["Instruction<br/>(IL code)"]
    Local["Local<br/>(variables)"]
    ExceptionHandler["ExceptionHandler"]
    
    MethodDef --> MethodBody
    MethodBody --> CilBody
    CilBody --> Instruction
    CilBody --> Local
    CilBody --> ExceptionHandler
    
    PropertyDef["PropertyDef"]
    EventDef["EventDef"]
    
    PropertyDef -.getter/setter.-> MethodDef
    EventDef -.add/remove/fire.-> MethodDef
```

**Sources:** [src/DotNet/MethodDef.cs:18](), [src/DotNet/TypeDef.cs:239-252](), [src/DotNet/PropertyDef.cs:156-226](), [src/DotNet/EventDef.cs:111-165]()

---

# Page: FieldDef, PropertyDef, and EventDef

# FieldDef, PropertyDef, and EventDef

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



This page documents the three core member definition classes that represent fields, properties, and events within .NET types. These classes are part of dnlib's in-memory metadata model and provide high-level representations of their respective metadata table rows (Field, Property, and Event tables).

For information about method definitions, see [MethodDef: Method Definitions](#4.2). For type definitions that contain these members, see [TypeDef: Type Definitions](#4.1).

---

## Overview

`FieldDef`, `PropertyDef`, and `EventDef` represent the three non-method member types that can be declared within a .NET type:

| Class | Represents | Metadata Table | Key Characteristics |
|-------|-----------|----------------|---------------------|
| `FieldDef` | Field member | Field table | Has type signature, optional constant value, optional RVA for initial data |
| `PropertyDef` | Property member | Property table | Composed of getter/setter methods, has property signature |
| `EventDef` | Event member | Event table | Composed of add/remove/invoke methods, has event type |

All three classes:
- Are owned by a `TypeDef` (their declaring type)
- Support custom attributes and custom debug information
- Implement `IMemberDef` interface
- Provide both user-created (`*User`) and metadata-loaded (`*MD`) implementations
- Are lazily loaded from metadata when reading assemblies

**Sources:** [src/DotNet/FieldDef.cs:1-741](), [src/DotNet/PropertyDef.cs:1-520](), [src/DotNet/EventDef.cs:1-416](), [src/DotNet/TypeDef.cs:225-464]()

---

## Member Definition Hierarchy

```mermaid
graph TB
    IMemberDef["IMemberDef<br/>(interface)"]
    IMemberRef["IMemberRef<br/>(interface)"]
    IHasCustomAttribute["IHasCustomAttribute<br/>(interface)"]
    
    TypeDef["TypeDef<br/>Type Definition"]
    
    FieldDef["FieldDef<br/>Field Definition"]
    PropertyDef["PropertyDef<br/>Property Definition"]
    EventDef["EventDef<br/>Event Definition"]
    MethodDef["MethodDef<br/>Method Definition"]
    
    FieldDefUser["FieldDefUser<br/>User-created"]
    FieldDefMD["FieldDefMD<br/>From metadata"]
    
    PropertyDefUser["PropertyDefUser<br/>User-created"]
    PropertyDefMD["PropertyDefMD<br/>From metadata"]
    
    EventDefUser["EventDefUser<br/>User-created"]
    EventDefMD["EventDefMD<br/>From metadata"]
    
    IMemberDef --> IMemberRef
    IMemberDef --> IHasCustomAttribute
    
    FieldDef -.implements.-> IMemberDef
    PropertyDef -.implements.-> IMemberDef
    EventDef -.implements.-> IMemberDef
    MethodDef -.implements.-> IMemberDef
    
    TypeDef -->|"Fields"| FieldDef
    TypeDef -->|"Properties"| PropertyDef
    TypeDef -->|"Events"| EventDef
    TypeDef -->|"Methods"| MethodDef
    
    FieldDef --> FieldDefUser
    FieldDef --> FieldDefMD
    
    PropertyDef --> PropertyDefUser
    PropertyDef --> PropertyDefMD
    
    EventDef --> EventDefUser
    EventDef --> EventDefMD
```

**Sources:** [src/DotNet/FieldDef.cs:16](), [src/DotNet/PropertyDef.cs:15](), [src/DotNet/EventDef.cs:15](), [src/DotNet/ICodedToken.cs:774-792](), [src/DotNet/TypeDef.cs:225-464]()

---

## FieldDef: Field Definitions

`FieldDef` represents a field member within a type. Fields are data members that store values, and can be instance fields (associated with each instance) or static fields (shared across all instances).

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Attributes` | `FieldAttributes` | Field attributes (visibility, static, literal, etc.) |
| `Name` | `UTF8String` | Field name |
| `Signature` | `CallingConventionSig` | Field signature (cast to `FieldSig`) |
| `FieldSig` | `FieldSig` | Strongly-typed field signature |
| `FieldType` | `TypeSig` | Type of the field |
| `DeclaringType` | `TypeDef` | The type that owns this field |
| `Constant` | `Constant` | Constant value (for literal fields) |
| `FieldOffset` | `uint?` | Field offset (for explicit layout types) |
| `InitialValue` | `byte[]` | Initial data (for fields with RVA) |
| `RVA` | `RVA` | Relative virtual address (for fields with HasFieldRVA) |
| `MarshalType` | `MarshalType` | Marshal type (for P/Invoke scenarios) |
| `ImplMap` | `ImplMap` | Implementation map (for P/Invoke fields) |

**Sources:** [src/DotNet/FieldDef.cs:88-367]()

### Field Attributes

```mermaid
graph LR
    FieldAttributes["FieldAttributes"]
    
    Access["Access Modifiers"]
    Flags["Field Flags"]
    
    FieldAttributes --> Access
    FieldAttributes --> Flags
    
    Access --> Private["Private"]
    Access --> Public["Public"]
    Access --> Assembly["Assembly"]
    Access --> Family["Family"]
    Access --> FamORAssem["FamilyOrAssembly"]
    
    Flags --> Static["Static"]
    Flags --> InitOnly["InitOnly (readonly)"]
    Flags --> Literal["Literal (const)"]
    Flags --> NotSerialized["NotSerialized"]
    Flags --> SpecialName["SpecialName"]
    Flags --> HasFieldRVA["HasFieldRVA"]
    Flags --> HasDefault["HasDefault"]
```

**Sources:** [src/DotNet/FieldDef.cs:88-616]()

### FieldDef Implementation Classes

```mermaid
graph TB
    FieldDef["FieldDef<br/>(abstract base)"]
    
    FieldDefUser["FieldDefUser<br/>User-created fields"]
    FieldDefMD["FieldDefMD<br/>Loaded from metadata"]
    
    FieldDef --> FieldDefUser
    FieldDef --> FieldDefMD
    
    Constructor1["FieldDefUser(name)"]
    Constructor2["FieldDefUser(name, signature)"]
    Constructor3["FieldDefUser(name, signature, attributes)"]
    
    FieldDefUser --> Constructor1
    FieldDefUser --> Constructor2
    FieldDefUser --> Constructor3
    
    ModuleDefMD["ModuleDefMD<br/>Metadata reader"]
    TablesStream["TablesStream<br/>Field table"]
    
    ModuleDefMD -->|"reads from"| TablesStream
    TablesStream -->|"creates"| FieldDefMD
```

**Sources:** [src/DotNet/FieldDef.cs:703-741](), [src/DotNet/FieldDef.cs:746-854]()

### Field-Specific Features

#### Constant Fields (Literals)

Fields with the `Literal` attribute (constants) have a `Constant` value stored in the Constant table. The `HasConstant` property returns `true` when a constant value exists.

```csharp
// From FieldDef.cs
public bool HasConstant => Constant is not null;

public ElementType ElementType {
    get {
        var c = Constant;
        return c is null ? ElementType.End : c.Type;
    }
}
```

**Sources:** [src/DotNet/FieldDef.cs:328-367](), [src/DotNet/FieldDef.cs:437-449]()

#### Fields with RVA (Initial Data)

Fields can have initial data stored at a specific RVA in the PE file. This is indicated by the `HasFieldRVA` attribute. The `InitialValue` property provides access to this data as a byte array.

```csharp
// From FieldDef.cs
public bool HasFieldRVA {
    get => ((FieldAttributes)attributes & FieldAttributes.HasFieldRVA) != 0;
    set => ModifyAttributes(value, FieldAttributes.HasFieldRVA);
}

public byte[] InitialValue { get; set; }
```

**Sources:** [src/DotNet/FieldDef.cs:202-286](), [src/DotNet/FieldDef.cs:613-616]()

#### Field Layout

For types with explicit layout, fields can have explicit offsets specified via the `FieldOffset` property. This corresponds to the FieldLayout table in metadata.

**Sources:** [src/DotNet/FieldDef.cs:118-154]()

#### Field Marshalling

Fields can specify marshalling information for interop scenarios through the `MarshalType` property. This is used when the field crosses managed/unmanaged boundaries.

**Sources:** [src/DotNet/FieldDef.cs:157-197]()

### Field Size Calculation

`FieldDef` provides methods to calculate the size of a field:

```csharp
// From FieldDef.cs
public uint GetFieldSize();
public bool GetFieldSize(out uint size);
```

The size calculation handles primitive types and resolves type definitions for complex types.

**Sources:** [src/DotNet/FieldDef.cs:624-697]()

---

## PropertyDef: Property Definitions

`PropertyDef` represents a property member within a type. Properties in .NET are syntactic sugar that provide controlled access to data through getter and setter methods. The property itself doesn't store data; it's a collection of accessor methods.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Attributes` | `PropertyAttributes` | Property attributes (SpecialName, RTSpecialName, HasDefault) |
| `Name` | `UTF8String` | Property name |
| `Type` | `CallingConventionSig` | Property signature (cast to `PropertySig`) |
| `PropertySig` | `PropertySig` | Strongly-typed property signature |
| `DeclaringType` | `TypeDef` | The type that owns this property |
| `Constant` | `Constant` | Default constant value (optional) |
| `GetMethod` | `MethodDef` | Primary getter method |
| `SetMethod` | `MethodDef` | Primary setter method |
| `GetMethods` | `IList<MethodDef>` | All getter methods |
| `SetMethods` | `IList<MethodDef>` | All setter methods |
| `OtherMethods` | `IList<MethodDef>` | Other associated methods |

**Sources:** [src/DotNet/PropertyDef.cs:46-336]()

### Property Composition Model

```mermaid
graph TB
    PropertyDef["PropertyDef"]
    
    GetMethod["GetMethod<br/>(primary getter)"]
    SetMethod["SetMethod<br/>(primary setter)"]
    
    GetMethods["GetMethods<br/>(all getters)"]
    SetMethods["SetMethods<br/>(all setters)"]
    OtherMethods["OtherMethods<br/>(other accessors)"]
    
    PropertySig["PropertySig<br/>Property signature"]
    Constant["Constant<br/>Default value (optional)"]
    
    PropertyDef -->|"primary"| GetMethod
    PropertyDef -->|"primary"| SetMethod
    PropertyDef -->|"collection"| GetMethods
    PropertyDef -->|"collection"| SetMethods
    PropertyDef -->|"collection"| OtherMethods
    
    PropertyDef --> PropertySig
    PropertyDef --> Constant
    
    GetMethods -.contains.-> GetMethod
    SetMethods -.contains.-> SetMethod
    
    MethodDef1["MethodDef (getter)"]
    MethodDef2["MethodDef (setter)"]
    MethodDef3["MethodDef (other)"]
    
    GetMethods --> MethodDef1
    SetMethods --> MethodDef2
    OtherMethods --> MethodDef3
```

**Sources:** [src/DotNet/PropertyDef.cs:154-254]()

### Property Accessor Methods

Properties expose their functionality through accessor methods. The most common pattern is a getter and a setter, but properties can have multiple accessors or be read-only/write-only.

#### Getter Methods

The `GetMethod` property provides the primary (first) getter method. Setting it to `null` clears all getters. The `GetMethods` collection contains all getter methods.

```csharp
// From PropertyDef.cs
public MethodDef GetMethod {
    get {
        if (otherMethods is null)
            InitializePropertyMethods();
        return getMethods.Count == 0 ? null : getMethods[0];
    }
    set {
        if (otherMethods is null)
            InitializePropertyMethods();
        if (value is null)
            getMethods.Clear();
        else if (getMethods.Count == 0)
            getMethods.Add(value);
        else
            getMethods[0] = value;
    }
}

public IList<MethodDef> GetMethods { get; }
```

**Sources:** [src/DotNet/PropertyDef.cs:154-204]()

#### Setter Methods

The `SetMethod` property provides the primary (first) setter method. Setting it to `null` clears all setters. The `SetMethods` collection contains all setter methods.

```csharp
// From PropertyDef.cs
public MethodDef SetMethod {
    get {
        if (otherMethods is null)
            InitializePropertyMethods();
        return setMethods.Count == 0 ? null : setMethods[0];
    }
    set {
        if (otherMethods is null)
            InitializePropertyMethods();
        if (value is null)
            setMethods.Clear();
        else if (setMethods.Count == 0)
            setMethods.Add(value);
        else
            setMethods[0] = value;
    }
}

public IList<MethodDef> SetMethods { get; }
```

**Sources:** [src/DotNet/PropertyDef.cs:177-214]()

#### Other Methods

The `OtherMethods` collection contains any additional accessor methods beyond standard getters and setters. This is rare but supported by the metadata format.

**Sources:** [src/DotNet/PropertyDef.cs:220-226]()

### Property Initialization

Property method initialization is lazy and thread-safe. When any of the method properties are first accessed, the initialization occurs:

**Sources:** [src/DotNet/PropertyDef.cs:228-257]()

### PropertyDef Implementation Classes

```mermaid
graph TB
    PropertyDef["PropertyDef<br/>(abstract base)"]
    
    PropertyDefUser["PropertyDefUser<br/>User-created properties"]
    PropertyDefMD["PropertyDefMD<br/>Loaded from metadata"]
    
    PropertyDef --> PropertyDefUser
    PropertyDef --> PropertyDefMD
    
    Constructor1["PropertyDefUser(name)"]
    Constructor2["PropertyDefUser(name, sig)"]
    Constructor3["PropertyDefUser(name, sig, flags)"]
    
    PropertyDefUser --> Constructor1
    PropertyDefUser --> Constructor2
    PropertyDefUser --> Constructor3
    
    MethodSemantics["MethodSemantics table<br/>Links methods to property"]
    TypeDefMD["TypeDefMD<br/>Owns property"]
    
    PropertyDefMD -->|"reads"| MethodSemantics
    TypeDefMD -->|"initializes"| PropertyDefMD
```

**Sources:** [src/DotNet/PropertyDef.cs:396-431](), [src/DotNet/PropertyDef.cs:436-519]()

### PropertySig: Property Signature

The `PropertySig` represents the signature of a property, including whether it has parameters (for indexed properties/indexers) and the property type.

**Sources:** [src/DotNet/PropertyDef.cs:294-297](), [src/DotNet/TypeDef.cs:1169-1189]()

### Empty Properties

A property is considered empty if it has no accessor methods:

```csharp
// From PropertyDef.cs
public bool IsEmpty =>
    GetMethods.Count == 0 &&
    setMethods.Count == 0 &&
    otherMethods.Count == 0;
```

**Sources:** [src/DotNet/PropertyDef.cs:262-266]()

---

## EventDef: Event Definitions

`EventDef` represents an event member within a type. Events in .NET follow the observer pattern and are composed of accessor methods for subscribing (add), unsubscribing (remove), and optionally invoking the event.

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Attributes` | `EventAttributes` | Event attributes (SpecialName, RTSpecialName) |
| `Name` | `UTF8String` | Event name |
| `EventType` | `ITypeDefOrRef` | The event handler delegate type |
| `DeclaringType` | `TypeDef` | The type that owns this event |
| `AddMethod` | `MethodDef` | Method for subscribing to the event |
| `RemoveMethod` | `MethodDef` | Method for unsubscribing from the event |
| `InvokeMethod` | `MethodDef` | Method for raising the event (optional) |
| `OtherMethods` | `IList<MethodDef>` | Other associated methods |

**Sources:** [src/DotNet/EventDef.cs:43-252]()

### Event Composition Model

```mermaid
graph TB
    EventDef["EventDef"]
    
    AddMethod["AddMethod<br/>(subscribe)"]
    RemoveMethod["RemoveMethod<br/>(unsubscribe)"]
    InvokeMethod["InvokeMethod<br/>(raise/fire)"]
    OtherMethods["OtherMethods<br/>(other accessors)"]
    
    EventType["EventType<br/>Delegate type"]
    
    EventDef --> AddMethod
    EventDef --> RemoveMethod
    EventDef --> InvokeMethod
    EventDef --> OtherMethods
    EventDef --> EventType
    
    MethodDefAdd["MethodDef<br/>add_EventName"]
    MethodDefRemove["MethodDef<br/>remove_EventName"]
    MethodDefInvoke["MethodDef<br/>raise_EventName"]
    
    AddMethod -.is.-> MethodDefAdd
    RemoveMethod -.is.-> MethodDefRemove
    InvokeMethod -.is.-> MethodDefInvoke
    
    DelegateType["ITypeDefOrRef<br/>EventHandler or custom delegate"]
    EventType -.references.-> DelegateType
```

**Sources:** [src/DotNet/EventDef.cs:60-192]()

### Event Accessor Methods

Events have three standard accessor methods, though only add and remove are required. The invoke method is optional and typically only present for explicitly implemented events.

#### Add Method

The `AddMethod` is called when code subscribes to the event (e.g., `obj.MyEvent += handler`). It takes a delegate parameter and registers it to be called when the event fires.

```csharp
// From EventDef.cs
public MethodDef AddMethod {
    get {
        if (otherMethods is null)
            InitializeEventMethods();
        return addMethod;
    }
    set {
        if (otherMethods is null)
            InitializeEventMethods();
        addMethod = value;
    }
}
```

**Sources:** [src/DotNet/EventDef.cs:108-122]()

#### Remove Method

The `RemoveMethod` is called when code unsubscribes from the event (e.g., `obj.MyEvent -= handler`). It takes a delegate parameter and removes it from the invocation list.

```csharp
// From EventDef.cs
public MethodDef RemoveMethod {
    get {
        if (otherMethods is null)
            InitializeEventMethods();
        return removeMethod;
    }
    set {
        if (otherMethods is null)
            InitializeEventMethods();
        removeMethod = value;
    }
}
```

**Sources:** [src/DotNet/EventDef.cs:141-154]()

#### Invoke Method

The `InvokeMethod` (also called raise or fire method) is optional and typically only present when explicitly implemented. Most events use compiler-generated backing fields instead.

```csharp
// From EventDef.cs
public MethodDef InvokeMethod {
    get {
        if (otherMethods is null)
            InitializeEventMethods();
        return invokeMethod;
    }
    set {
        if (otherMethods is null)
            InitializeEventMethods();
        invokeMethod = value;
    }
}
```

**Sources:** [src/DotNet/EventDef.cs:125-138]()

#### Other Methods

The `OtherMethods` collection can contain additional accessor methods beyond the standard add/remove/invoke pattern.

**Sources:** [src/DotNet/EventDef.cs:157-165]()

### Event Type

The `EventType` property specifies the delegate type that handlers must match. This is typically `EventHandler`, `EventHandler<T>`, or a custom delegate type.

**Sources:** [src/DotNet/EventDef.cs:60-68]()

### EventDef Implementation Classes

```mermaid
graph TB
    EventDef["EventDef<br/>(abstract base)"]
    
    EventDefUser["EventDefUser<br/>User-created events"]
    EventDefMD["EventDefMD<br/>Loaded from metadata"]
    
    EventDef --> EventDefUser
    EventDef --> EventDefMD
    
    Constructor1["EventDefUser(name)"]
    Constructor2["EventDefUser(name, type)"]
    Constructor3["EventDefUser(name, type, flags)"]
    
    EventDefUser --> Constructor1
    EventDefUser --> Constructor2
    EventDefUser --> Constructor3
    
    MethodSemantics["MethodSemantics table<br/>Links methods to event"]
    TypeDefMD["TypeDefMD<br/>Owns event"]
    
    EventDefMD -->|"reads"| MethodSemantics
    TypeDefMD -->|"initializes"| EventDefMD
```

**Sources:** [src/DotNet/EventDef.cs:304-339](), [src/DotNet/EventDef.cs:344-415]()

### Empty Events

An event is considered empty if it has no accessor methods:

```csharp
// From EventDef.cs
public bool IsEmpty =>
    AddMethod is null &&
    removeMethod is null &&
    invokeMethod is null &&
    otherMethods.Count == 0;
```

**Sources:** [src/DotNet/EventDef.cs:198-205]()

---

## TypeDef Member Collections

`TypeDef` maintains collections of these member types. The collections are lazily initialized when first accessed and use the `LazyList<T>` pattern for efficient loading from metadata.

```mermaid
graph TB
    TypeDef["TypeDef<br/>Type definition"]
    
    Fields["Fields<br/>IList&lt;FieldDef&gt;"]
    Properties["Properties<br/>IList&lt;PropertyDef&gt;"]
    Events["Events<br/>IList&lt;EventDef&gt;"]
    Methods["Methods<br/>IList&lt;MethodDef&gt;"]
    
    TypeDef -->|"owns"| Fields
    TypeDef -->|"owns"| Properties
    TypeDef -->|"owns"| Events
    TypeDef -->|"owns"| Methods
    
    FieldDef1["FieldDef"]
    FieldDef2["FieldDef"]
    
    PropertyDef1["PropertyDef"]
    PropertyDef2["PropertyDef"]
    
    EventDef1["EventDef"]
    EventDef2["EventDef"]
    
    MethodDef1["MethodDef (getter)"]
    MethodDef2["MethodDef (setter)"]
    MethodDef3["MethodDef (add)"]
    MethodDef4["MethodDef (remove)"]
    MethodDef5["MethodDef (regular)"]
    
    Fields --> FieldDef1
    Fields --> FieldDef2
    
    Properties --> PropertyDef1
    Properties --> PropertyDef2
    
    Events --> EventDef1
    Events --> EventDef2
    
    Methods --> MethodDef1
    Methods --> MethodDef2
    Methods --> MethodDef3
    Methods --> MethodDef4
    Methods --> MethodDef5
    
    PropertyDef1 -.uses.-> MethodDef1
    PropertyDef1 -.uses.-> MethodDef2
    
    EventDef1 -.uses.-> MethodDef3
    EventDef1 -.uses.-> MethodDef4
```

**Sources:** [src/DotNet/TypeDef.cs:225-464]()

### Field Collection

```csharp
// From TypeDef.cs
public IList<FieldDef> Fields {
    get {
        if (fields is null)
            InitializeFields();
        return fields;
    }
}
protected LazyList<FieldDef> fields;
```

**Sources:** [src/DotNet/TypeDef.cs:225-236]()

### Property Collection

```csharp
// From TypeDef.cs
public IList<PropertyDef> Properties {
    get {
        if (properties is null)
            InitializeProperties();
        return properties;
    }
}
protected LazyList<PropertyDef> properties;
```

**Sources:** [src/DotNet/TypeDef.cs:453-464]()

### Event Collection

```csharp
// From TypeDef.cs
public IList<EventDef> Events {
    get {
        if (events is null)
            InitializeEvents();
        return events;
    }
}
protected LazyList<EventDef> events;
```

**Sources:** [src/DotNet/TypeDef.cs:437-448]()

---

## Common Interfaces and Features

All three member definition classes share common functionality through interfaces they implement:

### IMemberDef Interface

All member definitions implement `IMemberDef`, which provides:
- `MDToken` - Metadata token identifying the member
- `Rid` - Row ID in the respective metadata table
- `DeclaringType` - The `TypeDef` that owns this member
- `Module` - The module containing this member
- `Name` - The member's name
- `FullName` - The member's fully-qualified name

**Sources:** [src/DotNet/ICodedToken.cs:774-783]()

### Custom Attributes

All three support custom attributes through `IHasCustomAttribute`:

```csharp
public CustomAttributeCollection CustomAttributes { get; }
public bool HasCustomAttributes { get; }
```

**Sources:** [src/DotNet/FieldDef.cs:48-61](), [src/DotNet/PropertyDef.cs:116-129](), [src/DotNet/EventDef.cs:71-84]()

### Custom Debug Information

All three support custom debug information through `IHasCustomDebugInformation`:

```csharp
public IList<PdbCustomDebugInfo> CustomDebugInfos { get; }
public bool HasCustomDebugInfos { get; }
int HasCustomDebugInformationTag { get; }
```

**Sources:** [src/DotNet/FieldDef.cs:64-83](), [src/DotNet/PropertyDef.cs:132-151](), [src/DotNet/EventDef.cs:87-106]()

### DeclaringType Property

All three have a `DeclaringType` property that references the `TypeDef` owning them. Setting this property automatically handles adding/removing the member from the appropriate collection:

```csharp
// Pattern used in all three classes
public TypeDef DeclaringType {
    get => declaringType2;
    set {
        var currentDeclaringType = DeclaringType2;
        if (currentDeclaringType == value)
            return;
        if (currentDeclaringType is not null)
            currentDeclaringType.Members.Remove(this);  // Removes from old owner
        if (value is not null)
            value.Members.Add(this);  // Adds to new owner
    }
}
```

**Sources:** [src/DotNet/FieldDef.cs:378-389](), [src/DotNet/PropertyDef.cs:302-313](), [src/DotNet/EventDef.cs:218-229]()

---

## Member Lookup Methods

`TypeDef` provides methods to find members by name and signature:

### Finding Fields

```csharp
// From TypeDef.cs
public FieldDef FindField(UTF8String name);
public FieldDef FindField(UTF8String name, FieldSig sig);
public FieldDef FindField(UTF8String name, FieldSig sig, SigComparerOptions options);
public IEnumerable<FieldDef> FindFields(UTF8String name);
```

**Sources:** [src/DotNet/TypeDef.cs:1131-1158]()

### Finding Properties

```csharp
// From TypeDef.cs
public PropertyDef FindProperty(UTF8String name);
public PropertyDef FindProperty(UTF8String name, PropertySig sig);
public PropertyDef FindProperty(UTF8String name, PropertySig sig, SigComparerOptions options);
public IEnumerable<PropertyDef> FindProperties(UTF8String name);
```

**Sources:** [src/DotNet/TypeDef.cs:1169-1218]()

### Finding Events

```csharp
// From TypeDef.cs
public EventDef FindEvent(UTF8String name);
public IEnumerable<EventDef> FindEvents(UTF8String name);
```

**Sources:** [src/DotNet/TypeDef.cs:1220-1244]()

---

## Full Name Formatting

Each member type has a `FullName` property that returns a formatted string representation:

```mermaid
graph TB
    FullNameFactory["FullNameFactory<br/>Static helper class"]
    
    FieldFullName["FieldFullName()"]
    PropertyFullName["PropertyFullName()"]
    EventFullName["EventFullName()"]
    
    FullNameFactory --> FieldFullName
    FullNameFactory --> PropertyFullName
    FullNameFactory --> EventFullName
    
    FieldDef["FieldDef.FullName"]
    PropertyDef["PropertyDef.FullName"]
    EventDef["EventDef.FullName"]
    
    FieldFullName -.called by.-> FieldDef
    PropertyFullName -.called by.-> PropertyDef
    EventFullName -.called by.-> EventDef
    
    Format1["DeclaringType.Name::FieldName FieldType"]
    Format2["DeclaringType.Name::PropertyName(params) PropertyType"]
    Format3["DeclaringType.Name::EventName EventType"]
    
    FieldDef --> Format1
    PropertyDef --> Format2
    EventDef --> Format3
```

**Sources:** [src/DotNet/FieldDef.cs:621](), [src/DotNet/PropertyDef.cs:336](), [src/DotNet/EventDef.cs:252]()

---

## Creating User Members

When creating new members programmatically (not loading from metadata), use the `*User` classes:

### Creating Fields

```csharp
// Example usage (not from codebase - illustrative)
var fieldSig = new FieldSig(module.CorLibTypes.Int32);
var field = new FieldDefUser("myField", fieldSig, FieldAttributes.Public);
typeDef.Fields.Add(field);
```

**Sources:** [src/DotNet/FieldDef.cs:706-741]()

### Creating Properties

```csharp
// Example usage (not from codebase - illustrative)
var propSig = PropertySig.CreateInstance(module.CorLibTypes.String);
var property = new PropertyDefUser("MyProperty", propSig, PropertyAttributes.None);

// Create and assign getter/setter methods
property.GetMethod = new MethodDefUser("get_MyProperty", ...);
property.SetMethod = new MethodDefUser("set_MyProperty", ...);

typeDef.Properties.Add(property);
```

**Sources:** [src/DotNet/PropertyDef.cs:396-431]()

### Creating Events

```csharp
// Example usage (not from codebase - illustrative)
var eventType = module.CorLibTypes.GetTypeRef("System", "EventHandler");
var event = new EventDefUser("MyEvent", eventType, EventAttributes.None);

// Create and assign accessor methods
event.AddMethod = new MethodDefUser("add_MyEvent", ...);
event.RemoveMethod = new MethodDefUser("remove_MyEvent", ...);

typeDef.Events.Add(event);
```

**Sources:** [src/DotNet/EventDef.cs:304-339]()

---

## Metadata Loading

When loading from PE files, `ModuleDefMD` creates `*MD` instances that lazily load data from the metadata tables:

### FieldDefMD

Reads from:
- Field table for core properties
- FieldLayout table for offsets
- FieldMarshal table for marshal types
- FieldRVA table for initial values
- Constant table for constant values
- ImplMap table for P/Invoke information

**Sources:** [src/DotNet/FieldDef.cs:746-854]()

### PropertyDefMD

Reads from:
- Property table for core properties
- MethodSemantics table (via `TypeDefMD`) for accessor methods
- Constant table for default values

The `TypeDefMD.InitializeProperty()` method populates the getter/setter/other method lists by reading the MethodSemantics table.

**Sources:** [src/DotNet/PropertyDef.cs:436-519]()

### EventDefMD

Reads from:
- Event table for core properties
- MethodSemantics table (via `TypeDefMD`) for accessor methods

The `TypeDefMD.InitializeEvent()` method populates the add/remove/invoke/other method lists by reading the MethodSemantics table.

**Sources:** [src/DotNet/EventDef.cs:344-415]()

---

## Lazy Loading Architecture

```mermaid
graph TB
    Access["Client accesses member property"]
    
    Check["Check if initialized"]
    Init["Initialize if needed"]
    Return["Return cached value"]
    
    Access --> Check
    Check -->|"not initialized"| Init
    Check -->|"initialized"| Return
    
    Init --> TablesStream["Read from TablesStream"]
    TablesStream --> CreateInstance["Create instance"]
    CreateInstance --> Cache["Cache in field"]
    Cache --> Return
    
    ThreadSafe["Thread-safe initialization<br/>using Interlocked.CompareExchange"]
    
    Init -.uses.-> ThreadSafe
```

All three classes use lazy initialization with thread-safe patterns. Properties like `Constant`, `MarshalType`, `FieldOffset`, accessor methods, etc. are only loaded when first accessed.

**Sources:** [src/DotNet/FieldDef.cs:140-360](), [src/DotNet/PropertyDef.cs:96-257](), [src/DotNet/EventDef.cs:167-183]()

---

## Summary Table

| Feature | FieldDef | PropertyDef | EventDef |
|---------|----------|-------------|----------|
| **Purpose** | Data storage | Controlled data access | Event notification |
| **Composition** | Single entity | Methods (get/set) | Methods (add/remove/invoke) |
| **Signature** | FieldSig | PropertySig | None (uses EventType) |
| **Can have Constant** | Yes | Yes | No |
| **Special data** | RVA, marshal type, offset | Default value | Delegate type |
| **Metadata table** | Field | Property | Event |
| **Related table** | FieldLayout, FieldRVA, FieldMarshal | MethodSemantics | MethodSemantics |

**Sources:** [src/DotNet/FieldDef.cs:16](), [src/DotNet/PropertyDef.cs:15](), [src/DotNet/EventDef.cs:15]()

---

# Page: Generic Parameters and Custom Attributes

# Generic Parameters and Custom Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyDef.cs](src/DotNet/AssemblyDef.cs)
- [src/DotNet/AssemblyNameInfo.cs](src/DotNet/AssemblyNameInfo.cs)
- [src/DotNet/AssemblyRef.cs](src/DotNet/AssemblyRef.cs)
- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/FileDef.cs](src/DotNet/FileDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/ModuleDef.cs](src/DotNet/ModuleDef.cs)
- [src/DotNet/ModuleDefMD.cs](src/DotNet/ModuleDefMD.cs)
- [src/DotNet/ModuleRef.cs](src/DotNet/ModuleRef.cs)
- [src/DotNet/ParamDef.cs](src/DotNet/ParamDef.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



This page documents generic type and method parameters, their constraints, and the custom attribute system that applies to all metadata definitions in dnlib. Generic parameters enable .NET's generics system (e.g., `List<T>`, `Dictionary<TKey, TValue>`), while custom attributes provide metadata annotations throughout assemblies.

For information about type signatures involving generics (e.g., `GenericInstSig`, `GenericVar`, `GenericMVar`), see [Type Signatures (TypeSig Hierarchy)](#5.1). For information about importing and comparing generic types, see [Signature Comparison (SigComparer)](#6.3) and [Importing Types (Importer)](#6.4).

---

## Overview of Generic Parameters and Custom Attributes

Generic parameters and custom attributes are fundamental to .NET's metadata model. Both systems attach additional information to type and member definitions:

- **Generic Parameters**: Define type variables (e.g., `T` in `List<T>`) with optional constraints
- **Custom Attributes**: Attach metadata annotations (e.g., `[Serializable]`, `[Obsolete]`) to any definition
- **Custom Debug Information**: Store PDB-specific metadata for debugging support

Both `TypeDef` and `MethodDef` can have generic parameters, while custom attributes can be attached to nearly any metadata element.

**Sources:** [src/DotNet/GenericParam.cs:1-30](), [src/DotNet/TypeDef.cs:255-266](), [src/DotNet/MethodDef.cs:132-144]()

---

## Generic Parameters (`GenericParam`)

### GenericParam Class Structure

The `GenericParam` class represents a row in the GenericParam metadata table and defines a type variable for a generic type or method.

```mermaid
classDiagram
    class GenericParam {
        +uint Rid
        +ITypeOrMethodDef Owner
        +ushort Number
        +GenericParamAttributes Flags
        +UTF8String Name
        +ITypeDefOrRef Kind
        +IList~GenericParamConstraint~ GenericParamConstraints
        +CustomAttributeCollection CustomAttributes
        +TypeDef DeclaringType
        +MethodDef DeclaringMethod
        +ModuleDef Module
    }
    
    class ITypeOrMethodDef {
        <<interface>>
    }
    
    class TypeDef {
        +IList~GenericParam~ GenericParameters
    }
    
    class MethodDef {
        +IList~GenericParam~ GenericParameters
    }
    
    class GenericParamConstraint {
        +GenericParam Owner
        +ITypeDefOrRef Constraint
    }
    
    GenericParam --> ITypeOrMethodDef : Owner
    GenericParam --> GenericParamConstraint : constraints
    TypeDef ..|> ITypeOrMethodDef
    MethodDef ..|> ITypeOrMethodDef
    TypeDef --> GenericParam : owns
    MethodDef --> GenericParam : owns
```

**Sources:** [src/DotNet/GenericParam.cs:12-180](), [src/DotNet/TypeDef.cs:255-266](), [src/DotNet/MethodDef.cs:132-144]()

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `Owner` | `ITypeOrMethodDef` | The declaring type or method (read-only after initialization) |
| `Number` | `ushort` | Zero-based position in the generic parameter list |
| `Name` | `UTF8String` | Parameter name (e.g., "T", "TKey", "TValue") |
| `Flags` | `GenericParamAttributes` | Variance and constraint flags |
| `Kind` | `ITypeDefOrRef` | Legacy .NET 1.1 constraint type (rarely used) |
| `GenericParamConstraints` | `IList<GenericParamConstraint>` | Type constraints (e.g., `where T : IDisposable`) |
| `DeclaringType` | `TypeDef` | Owner if it's a type, otherwise `null` |
| `DeclaringMethod` | `MethodDef` | Owner if it's a method, otherwise `null` |

**Sources:** [src/DotNet/GenericParam.cs:35-162]()

### Generic Parameter Attributes

The `GenericParamAttributes` flags control variance and constraints:

```mermaid
graph TB
    Flags["GenericParamAttributes"]
    
    Flags --> Variance["Variance Mask (0x0003)"]
    Flags --> Special["Special Constraint Mask (0x001C)"]
    
    Variance --> NonVariant["NonVariant (0x0000)<br/>No variance"]
    Variance --> Covariant["Covariant (0x0001)<br/>out T"]
    Variance --> Contravariant["Contravariant (0x0002)<br/>in T"]
    
    Special --> ReferenceType["ReferenceTypeConstraint (0x0004)<br/>where T : class"]
    Special --> NotNullable["NotNullableValueTypeConstraint (0x0008)<br/>where T : struct"]
    Special --> DefaultCtor["DefaultConstructorConstraint (0x0010)<br/>where T : new()"]
```

**Sources:** [src/DotNet/GenericParam.cs:203-245]()

### Example Usage Pattern

```csharp
// Access generic parameters from a TypeDef
TypeDef listType = module.Find("System.Collections.Generic.List`1", false);
if (listType.HasGenericParameters)
{
    GenericParam tParam = listType.GenericParameters[0];
    Console.WriteLine($"Name: {tParam.Name}");           // "T"
    Console.WriteLine($"Number: {tParam.Number}");       // 0
    Console.WriteLine($"Owner: {tParam.Owner.FullName}"); // "System.Collections.Generic.List`1"
}

// Access generic parameters from a MethodDef
MethodDef method = /* some generic method */;
foreach (var gp in method.GenericParameters)
{
    Console.WriteLine($"{gp.Name} at position {gp.Number}");
    if (gp.IsCovariant)
        Console.WriteLine("  Covariant (out)");
    if (gp.HasReferenceTypeConstraint)
        Console.WriteLine("  Must be reference type");
}
```

**Sources:** [src/DotNet/GenericParam.cs:35-162](), [src/DotNet/TypeDef.cs:255-266]()

---

## Generic Parameter Constraints

### GenericParamConstraint Overview

Generic parameter constraints specify base type or interface requirements for a generic parameter (e.g., `where T : IDisposable, new()`).

```mermaid
classDiagram
    class GenericParam {
        +IList~GenericParamConstraint~ GenericParamConstraints
        +bool HasGenericParamConstraints
    }
    
    class GenericParamConstraint {
        +uint Rid
        +GenericParam Owner
        +ITypeDefOrRef Constraint
        +CustomAttributeCollection CustomAttributes
    }
    
    class ITypeDefOrRef {
        <<interface>>
    }
    
    GenericParam "1" --> "*" GenericParamConstraint : owns
    GenericParamConstraint --> ITypeDefOrRef : Constraint type
```

**Sources:** [src/DotNet/GenericParam.cs:99-159](), [src/DotNet/ModuleDefMD.cs:58]()

### Constraint Types

Constraints are stored as references to types via the `Constraint` property of type `ITypeDefOrRef`:

| Constraint Example | Metadata Representation |
|-------------------|-------------------------|
| `where T : Stream` | `Constraint` = `TypeRef` to `System.IO.Stream` |
| `where T : IDisposable` | `Constraint` = `TypeRef` to `System.IDisposable` |
| `where T : List<int>` | `Constraint` = `TypeSpec` with `GenericInstSig` |
| `where T : U` | `Constraint` = `TypeSpec` with `GenericVar` or `GenericMVar` |

**Note:** The special constraints (`class`, `struct`, `new()`) are stored in `GenericParam.Flags`, not as `GenericParamConstraint` entries.

**Sources:** [src/DotNet/ModuleDefMD.cs:58]()

### Accessing Constraints

```csharp
GenericParam param = /* some generic parameter */;

// Check for constraints
if (param.HasGenericParamConstraints)
{
    foreach (var constraint in param.GenericParamConstraints)
    {
        Console.WriteLine($"Constraint: {constraint.Constraint.FullName}");
        
        // Access constraint custom attributes
        foreach (var ca in constraint.CustomAttributes)
            Console.WriteLine($"  Attribute: {ca.AttributeType.FullName}");
    }
}

// Check special constraints via flags
if (param.HasReferenceTypeConstraint)
    Console.WriteLine("Must be reference type (class)");
if (param.HasNotNullableValueTypeConstraint)
    Console.WriteLine("Must be value type (struct)");
if (param.HasDefaultConstructorConstraint)
    Console.WriteLine("Must have parameterless constructor (new())");
```

**Sources:** [src/DotNet/GenericParam.cs:157-159](), [src/DotNet/GenericParam.cs:247-263]()

---

## Custom Attributes

### CustomAttributeCollection Overview

Custom attributes are metadata annotations attached to nearly every metadata definition in .NET. dnlib represents them via `CustomAttributeCollection`, a collection accessible from types, methods, fields, parameters, and more.

```mermaid
graph TB
    subgraph "Definitions with Custom Attributes"
        ModuleDef["ModuleDef"]
        AssemblyDef["AssemblyDef"]
        TypeDef["TypeDef"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
        PropertyDef["PropertyDef"]
        EventDef["EventDef"]
        ParamDef["ParamDef"]
        GenericParam["GenericParam"]
    end
    
    subgraph "IHasCustomAttribute Interface"
        IHasCA["IHasCustomAttribute<br/>+CustomAttributeCollection CustomAttributes<br/>+bool HasCustomAttributes<br/>+int HasCustomAttributeTag"]
    end
    
    ModuleDef -.implements.-> IHasCA
    AssemblyDef -.implements.-> IHasCA
    TypeDef -.implements.-> IHasCA
    MethodDef -.implements.-> IHasCA
    FieldDef -.implements.-> IHasCA
    PropertyDef -.implements.-> IHasCA
    EventDef -.implements.-> IHasCA
    ParamDef -.implements.-> IHasCA
    GenericParam -.implements.-> IHasCA
    
    IHasCA --> CACollection["CustomAttributeCollection"]
    CACollection --> CustomAttribute["CustomAttribute instances"]
```

**Sources:** [src/DotNet/ICodedToken.cs:1-600](), [src/DotNet/ModuleDef.cs:139-151](), [src/DotNet/TypeDef.cs:469-480]()

### CustomAttribute Structure

Each custom attribute contains:

| Property | Type | Description |
|----------|------|-------------|
| `AttributeType` | `ICustomAttributeType` | The attribute's constructor (usually `MemberRef` or `MethodDef`) |
| `ConstructorArguments` | `IList<CAArgument>` | Positional constructor arguments |
| `NamedArguments` | `IList<CANamedArgument>` | Named field/property arguments |
| `RawData` | `byte[]` | Raw binary representation in the metadata |

**Sources:** Based on standard .NET metadata model

### Accessing Custom Attributes

```csharp
// From a TypeDef
TypeDef type = module.Find("MyNamespace.MyClass", false);
foreach (var ca in type.CustomAttributes)
{
    Console.WriteLine($"Attribute: {ca.AttributeType.FullName}");
    
    // Access constructor arguments
    foreach (var arg in ca.ConstructorArguments)
        Console.WriteLine($"  Arg: {arg.Type} = {arg.Value}");
    
    // Access named arguments (properties/fields)
    foreach (var namedArg in ca.NamedArguments)
        Console.WriteLine($"  {namedArg.Name} = {namedArg.Argument.Value}");
}

// Check for specific attribute
bool hasObsolete = type.CustomAttributes.IsDefined("System.ObsoleteAttribute");
```

### Adding Custom Attributes

```csharp
// Import the attribute type
var attrType = module.Import(typeof(System.SerializableAttribute));

// Create the custom attribute (using default constructor)
var ca = new CustomAttribute((ICustomAttributeType)attrType);

// Add to a type
type.CustomAttributes.Add(ca);

// Create attribute with arguments
var obsoleteType = module.Import(typeof(System.ObsoleteAttribute));
var obsoleteCtor = /* find the constructor */;
var obsoleteCA = new CustomAttribute(obsoleteCtor,
    new[] { new CAArgument(module.CorLibTypes.String, "This is obsolete") });
method.CustomAttributes.Add(obsoleteCA);
```

**Sources:** [src/DotNet/TypeDef.cs:469-480](), [src/DotNet/MethodDef.cs:269-281]()

---

## Custom Debug Information

### PdbCustomDebugInfo Overview

Custom debug information provides PDB-specific metadata for debugging support. Unlike standard custom attributes, these are stored in PDB files and are only available when a PDB is loaded.

```mermaid
graph TB
    subgraph "Definitions with Debug Info"
        ModuleDef["ModuleDef"]
        TypeDef["TypeDef"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
        PropertyDef["PropertyDef"]
        EventDef["EventDef"]
        GenericParam["GenericParam"]
    end
    
    subgraph "IHasCustomDebugInformation"
        Interface["IHasCustomDebugInformation<br/>+IList~PdbCustomDebugInfo~ CustomDebugInfos<br/>+bool HasCustomDebugInfos<br/>+int HasCustomDebugInformationTag"]
    end
    
    ModuleDef -.implements.-> Interface
    TypeDef -.implements.-> Interface
    MethodDef -.implements.-> Interface
    FieldDef -.implements.-> Interface
    PropertyDef -.implements.-> Interface
    EventDef -.implements.-> Interface
    GenericParam -.implements.-> Interface
    
    Interface --> PdbList["IList~PdbCustomDebugInfo~"]
    PdbList --> PdbInfo["PdbCustomDebugInfo instances<br/>- PdbStateMachineHoistedLocalScopesCustomDebugInfo<br/>- PdbAsyncMethodSteppingInformationCustomDebugInfo<br/>- PdbDynamicLocalVariablesCustomDebugInfo<br/>- etc."]
```

**Sources:** [src/DotNet/ModuleDef.cs:153-173](), [src/DotNet/TypeDef.cs:482-505](), [src/DotNet/MethodDef.cs:283-303]()

### Custom Debug Info Types

dnlib supports various PDB custom debug info types:

| Type | Purpose |
|------|---------|
| `PdbStateMachineHoistedLocalScopesCustomDebugInfo` | Scope information for async/iterator locals |
| `PdbAsyncMethodSteppingInformationCustomDebugInfo` | Async method stepping points |
| `PdbDynamicLocalVariablesCustomDebugInfo` | C# `dynamic` type information |
| `PdbDefaultNamespaceCustomDebugInfo` | Default namespace for VB.NET |
| `PdbTupleElementNamesCustomDebugInfo` | Tuple element names (C# 7+) |

**Sources:** [src/DotNet/Pdb/]() (namespace)

### Accessing Custom Debug Information

```csharp
// Load module with PDB
var module = ModuleDefMD.Load("MyAssembly.dll");
module.LoadPdb(); // Loads MyAssembly.pdb if available

// Check if PDB was loaded
if (module.PdbState != null)
{
    // Access debug info from a method
    MethodDef method = /* some method */;
    if (method.HasCustomDebugInfos)
    {
        foreach (var debugInfo in method.CustomDebugInfos)
        {
            Console.WriteLine($"Debug info type: {debugInfo.GetType().Name}");
            
            // Handle specific types
            if (debugInfo is PdbAsyncMethodSteppingInformationCustomDebugInfo asyncInfo)
            {
                Console.WriteLine($"Async kickoff method: {asyncInfo.KickoffMethod}");
            }
        }
    }
}
```

**Sources:** [src/DotNet/ModuleDef.cs:512](), [src/DotNet/ModuleDefMD.cs:416-483]()

### Initialization from PDB

Custom debug information is lazily initialized from the PDB file when accessed:

```mermaid
sequenceDiagram
    participant Client
    participant Method as MethodDef
    participant Module as ModuleDefMD
    participant PdbState
    
    Client->>Method: CustomDebugInfos
    Method->>Method: Check if initialized
    alt Not initialized
        Method->>Method: InitializeCustomDebugInfos()
        Method->>Module: InitializeCustomDebugInfos(token, gpContext, result)
        Module->>PdbState: InitializeCustomDebugInfos(...)
        PdbState-->>Method: Populates list
    end
    Method-->>Client: IList<PdbCustomDebugInfo>
```

**Sources:** [src/DotNet/ModuleDefMD.cs:485-490](), [src/DotNet/TypeDef.cs:503-505](), [src/DotNet/MethodDef.cs:301-303]()

---

## Relationship Between Generic Parameters and Custom Attributes

### Unified Metadata Model

Both generic parameters and custom attributes participate in the same metadata tagging system:

```mermaid
graph TB
    subgraph "Core Metadata Elements"
        TypeDef["TypeDef"]
        MethodDef["MethodDef"]
    end
    
    subgraph "Generic System"
        GenericParams["GenericParameters<br/>IList~GenericParam~"]
        GenericParam["GenericParam<br/>- Number<br/>- Name<br/>- Flags"]
        Constraints["GenericParamConstraints<br/>IList~GenericParamConstraint~"]
    end
    
    subgraph "Attribute System"
        TypeCA["CustomAttributes"]
        MethodCA["CustomAttributes"]
        ParamCA["GenericParam.CustomAttributes"]
        ConstraintCA["GenericParamConstraint.CustomAttributes"]
    end
    
    TypeDef --> GenericParams
    MethodDef --> GenericParams
    GenericParams --> GenericParam
    GenericParam --> Constraints
    
    TypeDef --> TypeCA
    MethodDef --> MethodCA
    GenericParam --> ParamCA
    Constraints --> ConstraintCA
```

**Sources:** [src/DotNet/TypeDef.cs:255-266,469-480](), [src/DotNet/MethodDef.cs:132-144,269-281](), [src/DotNet/GenericParam.cs:99-159]()

### Example: Complete Generic Type Analysis

```csharp
TypeDef type = module.Find("System.Collections.Generic.Dictionary`2", false);

// Analyze custom attributes on the type
Console.WriteLine($"Type: {type.FullName}");
foreach (var ca in type.CustomAttributes)
    Console.WriteLine($"  Type Attribute: {ca.AttributeType.FullName}");

// Analyze generic parameters
foreach (var gp in type.GenericParameters)
{
    Console.WriteLine($"Generic Parameter: {gp.Name} (position {gp.Number})");
    
    // Attributes on the generic parameter itself
    foreach (var ca in gp.CustomAttributes)
        Console.WriteLine($"  Param Attribute: {ca.AttributeType.FullName}");
    
    // Constraints
    foreach (var constraint in gp.GenericParamConstraints)
    {
        Console.WriteLine($"  Constraint: {constraint.Constraint.FullName}");
        
        // Attributes on the constraint
        foreach (var ca in constraint.CustomAttributes)
            Console.WriteLine($"    Constraint Attribute: {ca.AttributeType.FullName}");
    }
    
    // Debug information
    foreach (var debugInfo in gp.CustomDebugInfos)
        Console.WriteLine($"  Debug Info: {debugInfo.GetType().Name}");
}
```

**Sources:** [src/DotNet/TypeDef.cs:255-266,469-480](), [src/DotNet/GenericParam.cs:35-162]()

---

## Implementation Details

### Lazy Initialization Pattern

Both generic parameters and custom attributes use lazy initialization to avoid loading metadata until needed:

```mermaid
graph LR
    Access["Access Property<br/>(e.g., GenericParameters)"]
    Check{"Is null?"}
    Initialize["Call Initialize method<br/>via Interlocked.CompareExchange"]
    Return["Return collection"]
    
    Access --> Check
    Check -->|Yes| Initialize
    Check -->|No| Return
    Initialize --> Return
```

**Key methods:**
- `TypeDef.InitializeGenericParameters()` at [src/DotNet/TypeDef.cs:265-266]()
- `TypeDef.InitializeCustomAttributes()` at [src/DotNet/TypeDef.cs:479-480]()
- `GenericParam.InitializeGenericParamConstraints()` at [src/DotNet/GenericParam.cs:112-113]()

**Sources:** [src/DotNet/TypeDef.cs:255-266,469-480](), [src/DotNet/GenericParam.cs:102-113]()

### Thread Safety

When compiled with `THREAD_SAFE` defined, all initialization uses `Interlocked.CompareExchange` to ensure thread-safe lazy initialization:

```csharp
protected virtual void InitializeCustomAttributes() =>
    Interlocked.CompareExchange(ref customAttributes, new CustomAttributeCollection(), null);
```

This pattern ensures only one thread creates the collection, preventing race conditions.

**Sources:** [src/DotNet/TypeDef.cs:23-25,479-480](), [src/DotNet/GenericParam.cs:112-113]()

### Metadata Reading (ModuleDefMD)

When loading from a PE file, `ModuleDefMD` populates these collections from metadata tables:

| Collection | Source Table | Reader |
|------------|--------------|--------|
| `GenericParameters` | GenericParam table | `listGenericParamMD` at [src/DotNet/ModuleDefMD.cs:56]() |
| `GenericParamConstraints` | GenericParamConstraint table | `listGenericParamConstraintMD` at [src/DotNet/ModuleDefMD.cs:58]() |
| `CustomAttributes` | CustomAttribute table | Via `CustomAttributeCollection` |
| `CustomDebugInfos` | PDB file | Via `PdbState` at [src/DotNet/ModuleDefMD.cs:485-490]() |

**Sources:** [src/DotNet/ModuleDefMD.cs:56-58,531-533](), [src/DotNet/ModuleDefMD.cs:485-490]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/ExportedType.cs](src/DotNet/ExportedType.cs)
- [src/DotNet/IType.cs](src/DotNet/IType.cs)
- [src/DotNet/MemberRef.cs](src/DotNet/MemberRef.cs)
- [src/DotNet/MethodSpec.cs](src/DotNet/MethodSpec.cs)
- [src/DotNet/TypeRef.cs](src/DotNet/TypeRef.cs)
- [src/DotNet/TypeSig.cs](src/DotNet/TypeSig.cs)
- [src/DotNet/TypeSpec.cs](src/DotNet/TypeSpec.cs)

</details>



## Purpose and Scope

This document describes dnlib's type system, which provides in-memory representations of .NET types, type signatures, and type references. The type system is the foundation for representing all type information in .NET assemblies, from simple primitive types to complex generic instantiations.

This page provides a high-level overview of the type system architecture. For detailed information about specific components:
- Type signatures (the `TypeSig` hierarchy) are covered in [Type Signatures (TypeSig Hierarchy)](#5.1)
- Type references (`TypeRef`, `TypeSpec`, `ExportedType`) are covered in [Type References and Specifications](#5.2)
- Member references (`MemberRef`, `MethodSpec`) are covered in [Member References](#5.3)

For information about resolution (converting references to definitions), see [Resolution and Import System](#6).

---

## Core Type System Components

The dnlib type system consists of three primary categories of types:

| Category | Purpose | Key Classes | Metadata Table |
|----------|---------|-------------|----------------|
| **Type Signatures** | In-memory representation of type usage | `TypeSig`, `CorLibTypeSig`, `GenericInstSig`, `PtrSig`, etc. | TypeSpec (indirectly) |
| **Type References** | References to types (possibly external) | `TypeRef`, `TypeSpec`, `ExportedType` | TypeRef, TypeSpec, ExportedType |
| **Type Definitions** | Actual type implementations | `TypeDef` | TypeDef |

**Sources:** [src/DotNet/TypeSig.cs:1-250](), [src/DotNet/TypeRef.cs:1-50](), [src/DotNet/IType.cs:1-73]()

---

## Type System Architecture

The following diagram shows the relationships between the major type system components:

```mermaid
graph TB
    subgraph "Type Signatures - In-Memory Representation"
        TypeSig["TypeSig<br/>(abstract base)"]
        LeafSig["LeafSig<br/>(terminal types)"]
        NonLeafSig["NonLeafSig<br/>(wrapper types)"]
        
        TypeSig --> LeafSig
        TypeSig --> NonLeafSig
        
        LeafSig --> TypeDefOrRefSig["TypeDefOrRefSig<br/>(wraps ITypeDefOrRef)"]
        LeafSig --> GenericSig["GenericSig<br/>(GenericVar/GenericMVar)"]
        LeafSig --> GenericInstSig["GenericInstSig<br/>(List&lt;int&gt;)"]
        LeafSig --> FnPtrSig["FnPtrSig<br/>(function pointer)"]
        
        NonLeafSig --> PtrSig["PtrSig<br/>(pointer)"]
        NonLeafSig --> ByRefSig["ByRefSig<br/>(by reference)"]
        NonLeafSig --> ArraySigBase["ArraySigBase<br/>(arrays)"]
        NonLeafSig --> ModifierSig["ModifierSig<br/>(C modifiers)"]
    end
    
    subgraph "Type References - Cross-Module Types"
        ITypeDefOrRef["ITypeDefOrRef<br/>(interface)"]
        TypeRef["TypeRef<br/>(external type ref)"]
        TypeSpec["TypeSpec<br/>(wraps TypeSig)"]
        ExportedType["ExportedType<br/>(type forwarding)"]
        TypeDef["TypeDef<br/>(actual definition)"]
        
        ITypeDefOrRef -.implemented by.-> TypeRef
        ITypeDefOrRef -.implemented by.-> TypeSpec
        ITypeDefOrRef -.implemented by.-> TypeDef
    end
    
    subgraph "Member References"
        MemberRef["MemberRef<br/>(field/method ref)"]
        MethodSpec["MethodSpec<br/>(generic method)"]
    end
    
    TypeDefOrRefSig -.contains.-> ITypeDefOrRef
    TypeSpec -.contains.-> TypeSig
    GenericInstSig -.contains.-> TypeSig
    PtrSig -.wraps.-> TypeSig
    ByRefSig -.wraps.-> TypeSig
    ArraySigBase -.wraps.-> TypeSig
    
    TypeRef -.resolves to.-> TypeDef
    TypeSpec -.resolves to.-> TypeDef
    ExportedType -.resolves to.-> TypeDef
    
    MemberRef -.references.-> ITypeDefOrRef
    MethodSpec -.references.-> IMethodDefOrRef
```

**Sources:** [src/DotNet/TypeSig.cs:7-35](), [src/DotNet/TypeRef.cs:15](), [src/DotNet/TypeSpec.cs:15](), [src/DotNet/ExportedType.cs:14]()

---

## The IType Interface

All types in dnlib implement the `IType` interface, which provides a common abstraction for working with types regardless of their concrete implementation:

```mermaid
graph LR
    IType["IType"]
    
    IType --> TypeSig["TypeSig<br/>(signatures)"]
    IType --> TypeRef["TypeRef<br/>(references)"]
    IType --> TypeDef["TypeDef<br/>(definitions)"]
    IType --> TypeSpec["TypeSpec<br/>(specifications)"]
    IType --> ExportedType["ExportedType<br/>(forwarded types)"]
    
    IType -.provides.-> Properties["• TypeName<br/>• Namespace<br/>• FullName<br/>• ReflectionFullName<br/>• AssemblyQualifiedName<br/>• IsValueType<br/>• IsPrimitive<br/>• ScopeType<br/>• DefinitionAssembly"]
```

The `IType` interface provides key properties:

| Property | Description | Example |
|----------|-------------|---------|
| `TypeName` | Simple type name | `"String"` |
| `Namespace` | Type namespace | `"System"` |
| `FullName` | Complete type name | `"System.String"` |
| `ReflectionFullName` | Reflection-compatible name | `"System.String"` |
| `AssemblyQualifiedName` | Name with assembly | `"System.String, mscorlib, Version=..."` |
| `ScopeType` | Root type defining scope | The `TypeDef` or `TypeRef` |
| `DefinitionAssembly` | Assembly containing type | The `IAssembly` reference |
| `IsValueType` | Is value type | `true` for structs |
| `IsPrimitive` | Is primitive type | `true` for int, bool, etc. |

**Sources:** [src/DotNet/IType.cs:4-72]()

---

## Type Signatures vs. Type References

A key distinction in dnlib's type system is between **type signatures** and **type references**:

### Type Signatures (TypeSig)

Type signatures represent the **syntactic structure** of how types are used in signatures, fields, local variables, etc. They form a tree structure describing type modifiers and composition.

**Key characteristics:**
- Represent type **usage** patterns (e.g., "pointer to int", "array of string")
- Form a compositional hierarchy (wrappers around base types)
- Stored in `#Blob` heap in metadata
- Do not directly map to metadata tables

**Example:** `int**[]` (array of pointers to pointers to int) is represented as:
```
SZArraySig → PtrSig → PtrSig → CorLibTypeSig(Int32)
```

### Type References (TypeRef, TypeSpec, ExportedType)

Type references represent **references to actual types**, which may be defined in other modules or assemblies.

**Key characteristics:**
- Each has a metadata table row (TypeRef, TypeSpec, ExportedType)
- Can be **resolved** to a `TypeDef` (the actual type definition)
- Used when referencing types across module boundaries
- `TypeSpec` wraps a `TypeSig` for generic instantiations

**Example:** A reference to `List<int>` from `mscorlib` is represented as:
```
TypeSpec → GenericInstSig → (ClassSig → TypeRef("List`1")) + [CorLibTypeSig(Int32)]
```

**Sources:** [src/DotNet/TypeSig.cs:38-249](), [src/DotNet/TypeRef.cs:15-289](), [src/DotNet/TypeSpec.cs:15-254]()

---

## Type Signature Hierarchy Overview

The `TypeSig` class hierarchy in [src/DotNet/TypeSig.cs:7-35]() is organized into two major branches:

### Leaf Signatures (LeafSig)

Leaf signatures are **terminal nodes** in the type tree—they don't wrap other types. The `Next` property always returns `null`.

| Class | Element Type | Description | Example |
|-------|--------------|-------------|---------|
| `CorLibTypeSig` | Varies | Core library primitives | `System.Int32`, `System.String` |
| `ClassSig` | `Class` | Reference types | Class references |
| `ValueTypeSig` | `ValueType` | Value types | Struct references |
| `GenericVar` | `Var` | Generic type parameter | `T` in `List<T>` |
| `GenericMVar` | `MVar` | Generic method parameter | `T` in `Method<T>()` |
| `GenericInstSig` | `GenericInst` | Generic instantiation | `List<int>` |
| `FnPtrSig` | `FnPtr` | Function pointer | Unmanaged function pointer |
| `SentinelSig` | `Sentinel` | Vararg sentinel | Marks end of fixed params |

### Non-Leaf Signatures (NonLeafSig)

Non-leaf signatures **wrap** another type signature. The `Next` property returns the wrapped type.

| Class | Element Type | Description | Example |
|-------|--------------|-------------|---------|
| `PtrSig` | `Ptr` | Unmanaged pointer | `int*` |
| `ByRefSig` | `ByRef` | Managed reference | `ref int` in C# |
| `SZArraySig` | `SZArray` | Single-dim array (zero-based) | `int[]` |
| `ArraySig` | `Array` | Multi-dimensional array | `int[,]` |
| `CModReqdSig` | `CModReqd` | Required C modifier | `volatile int` |
| `CModOptSig` | `CModOpt` | Optional C modifier | Custom modifiers |
| `PinnedSig` | `Pinned` | Pinned type | Pinned local variables |

For detailed information on each type signature class, see [Type Signatures (TypeSig Hierarchy)](#5.1).

**Sources:** [src/DotNet/TypeSig.cs:7-35](), [src/DotNet/TypeSig.cs:469-477](), [src/DotNet/TypeSig.cs:907-921]()

---

## Type Reference Components

### TypeRef - External Type References

`TypeRef` represents a reference to a type defined in another module or assembly. It has:

- **ResolutionScope**: Where to find the type (`AssemblyRef`, `ModuleRef`, or nested `TypeRef`)
- **Namespace**: Type namespace
- **Name**: Type name
- **Resolve()**: Method to find the corresponding `TypeDef`

**Example usage:**
```
TypeRef for System.String:
  - ResolutionScope: AssemblyRef("mscorlib")
  - Namespace: "System"
  - Name: "String"
```

### TypeSpec - Generic Instantiations

`TypeSpec` wraps a `TypeSig` to represent generic type instantiations and complex type constructs that don't fit in `TypeRef`.

**Common uses:**
- Generic instantiations: `List<int>`, `Dictionary<string, int>`
- Array types: `int[]`, `string[,]`
- Pointer types: `int*`
- Generic parameters: `T`, `!0`

### ExportedType - Type Forwarding

`ExportedType` enables type forwarding, where a type's implementation has moved to a different assembly but the original assembly still exports the type for compatibility.

**Properties:**
- **TypeDefId**: Token of the original TypeDef
- **TypeName/TypeNamespace**: Type identification
- **Implementation**: Where the type is now located (`AssemblyRef` or `FileDef`)
- **IsForwarder**: Indicates this is a forwarded type

For detailed information, see [Type References and Specifications](#5.2).

**Sources:** [src/DotNet/TypeRef.cs:15-289](), [src/DotNet/TypeSpec.cs:15-254](), [src/DotNet/ExportedType.cs:14-601]()

---

## Member Reference Components

### MemberRef - Field and Method References

`MemberRef` represents a reference to a field or method, possibly in an external assembly.

**Key properties:**
- **Class**: The declaring type (`IMemberRefParent`)
- **Name**: Member name
- **Signature**: `FieldSig` or `MethodSig`
- **IsFieldRef**: True if this references a field
- **IsMethodRef**: True if this references a method
- **Resolve()**: Returns `FieldDef` or `MethodDef`

### MethodSpec - Generic Method Instantiations

`MethodSpec` represents an instantiation of a generic method with specific type arguments.

**Properties:**
- **Method**: The generic method (`IMethodDefOrRef`)
- **Instantiation**: `GenericInstMethodSig` containing type arguments

**Example:**
```
MethodSpec for List<int>.ToArray<int>():
  - Method: MemberRef(List<T>.ToArray<TOutput>)
  - Instantiation: GenericInstMethodSig([System.Int32])
```

For detailed information, see [Member References](#5.3).

**Sources:** [src/DotNet/MemberRef.cs:14-389](), [src/DotNet/MethodSpec.cs:14-258]()

---

## Type System Data Flow

The following diagram illustrates how type information flows through dnlib during assembly reading and writing:

```mermaid
flowchart TB
    subgraph Read["Reading Assembly"]
        BlobHeap["#Blob Heap<br/>(type signatures)"]
        TypeRefTable["TypeRef Table<br/>(external refs)"]
        TypeSpecTable["TypeSpec Table<br/>(generic types)"]
        
        BlobHeap --> ParseSig["SignatureReader<br/>parses blob"]
        TypeRefTable --> CreateTypeRef["Create TypeRef<br/>instances"]
        TypeSpecTable --> CreateTypeSpec["Create TypeSpec<br/>instances"]
        
        ParseSig --> TypeSigTree["TypeSig tree<br/>(in-memory)"]
        CreateTypeSpec --> TypeSigTree
    end
    
    subgraph Memory["In-Memory Model"]
        TypeSigTree --> TypeDefMD["TypeDefMD/MethodDefMD<br/>(lazy-loaded)"]
        CreateTypeRef --> Resolution["Resolution<br/>(TypeRef → TypeDef)"]
        TypeDefMD --> ManipulateAPI["Client API<br/>Manipulation"]
    end
    
    subgraph Write["Writing Assembly"]
        ManipulateAPI --> MetadataWriter["Metadata Writer"]
        MetadataWriter --> SerializeSig["Serialize TypeSig<br/>to blob"]
        MetadataWriter --> WriteTypeRef["Write TypeRef rows"]
        MetadataWriter --> WriteTypeSpec["Write TypeSpec rows"]
        
        SerializeSig --> OutputBlob["Output #Blob"]
        WriteTypeRef --> OutputTables["Output Tables"]
        WriteTypeSpec --> OutputTables
    end
    
    Resolution -.provides.-> ManipulateAPI
```

**Key processes:**

1. **Reading**: Blob signatures are parsed into `TypeSig` trees; table rows become `TypeRef`/`TypeSpec` instances
2. **Memory**: Type information is manipulated through dnlib's API; references can be resolved to definitions
3. **Writing**: Type signatures are serialized back to blobs; table rows are written with correct tokens

**Sources:** [src/DotNet/TypeSig.cs:1-50](), [src/DotNet/TypeRef.cs:1-50](), [src/DotNet/TypeSpec.cs:149-210]()

---

## Working with Types - Common Patterns

### Checking Type Identity

```csharp
// Check if a TypeSig is a specific corlib type
if (typeSig.IsCorLibType && typeSig.ToCorLibTypeSig().ElementType == ElementType.String) {
    // This is System.String
}

// Remove modifiers and pinned to get the actual type
TypeSig actualType = typeSig.RemovePinnedAndModifiers();
```

### Navigating Type Structure

```csharp
// For non-leaf types, get the wrapped type
TypeSig innerType = ptrSig.Next;  // PtrSig wraps another type

// For generic instantiations
if (typeSig is GenericInstSig gis) {
    ClassOrValueTypeSig genericType = gis.GenericType;  // List<T>
    IList<TypeSig> args = gis.GenericArguments;  // [int]
}
```

### Type Resolution

```csharp
// Resolve a TypeRef to its TypeDef
TypeRef typeRef = ...;
TypeDef typeDef = typeRef.Resolve();

// Resolve a MemberRef to a FieldDef or MethodDef
MemberRef memberRef = ...;
IMemberForwarded member = memberRef.Resolve();
if (member is MethodDef methodDef) {
    // It's a method
}
```

**Sources:** [src/DotNet/TypeSig.cs:252-467](), [src/DotNet/TypeRef.cs:233-268](), [src/DotNet/MemberRef.cs:311-367]()

---

## Type System Metadata Tables

The type system spans multiple metadata tables:

| Metadata Table | RID Token | Purpose | dnlib Class |
|----------------|-----------|---------|-------------|
| TypeDef | 0x02 | Type definitions | `TypeDef` |
| TypeRef | 0x01 | Type references | `TypeRef` |
| TypeSpec | 0x1B | Generic types & signatures | `TypeSpec` |
| MemberRef | 0x0A | Field/method references | `MemberRef` |
| MethodSpec | 0x2B | Generic method instantiations | `MethodSpec` |
| ExportedType | 0x27 | Type forwarding | `ExportedType` |

**Coded tokens** that can reference types:
- **TypeDefOrRef**: Can be `TypeDef`, `TypeRef`, or `TypeSpec`
- **MemberRefParent**: Can be `TypeDef`, `TypeRef`, `ModuleRef`, `MethodDef`, or `TypeSpec`
- **ResolutionScope**: Can be `Module`, `ModuleRef`, `AssemblyRef`, or `TypeRef`

**Sources:** [src/DotNet/TypeSig.cs:54-62](), [src/DotNet/TypeRef.cs:31-49](), [src/DotNet/TypeSpec.cs:26-41]()

---

## Type Signature Element Types

Each `TypeSig` subclass corresponds to a specific `ElementType` from the ECMA-335 specification:

| ElementType | Value | TypeSig Class | Description |
|-------------|-------|---------------|-------------|
| `End` | 0x00 | - | Marks end of list |
| `Void` | 0x01 | `CorLibTypeSig` | System.Void |
| `Boolean` | 0x02 | `CorLibTypeSig` | System.Boolean |
| `Char` | 0x03 | `CorLibTypeSig` | System.Char |
| `I1` | 0x04 | `CorLibTypeSig` | System.SByte |
| `U1` | 0x05 | `CorLibTypeSig` | System.Byte |
| `I2` | 0x06 | `CorLibTypeSig` | System.Int16 |
| `U2` | 0x07 | `CorLibTypeSig` | System.UInt16 |
| `I4` | 0x08 | `CorLibTypeSig` | System.Int32 |
| `U4` | 0x09 | `CorLibTypeSig` | System.UInt32 |
| `I8` | 0x0A | `CorLibTypeSig` | System.Int64 |
| `U8` | 0x0B | `CorLibTypeSig` | System.UInt64 |
| `R4` | 0x0C | `CorLibTypeSig` | System.Single |
| `R8` | 0x0D | `CorLibTypeSig` | System.Double |
| `String` | 0x0E | `CorLibTypeSig` | System.String |
| `Ptr` | 0x0F | `PtrSig` | Unmanaged pointer |
| `ByRef` | 0x10 | `ByRefSig` | Managed reference |
| `ValueType` | 0x11 | `ValueTypeSig` | Value type |
| `Class` | 0x12 | `ClassSig` | Reference type |
| `Var` | 0x13 | `GenericVar` | Generic type param |
| `Array` | 0x14 | `ArraySig` | Multi-dim array |
| `GenericInst` | 0x15 | `GenericInstSig` | Generic instantiation |
| `SZArray` | 0x1D | `SZArraySig` | Single-dim array |
| `FnPtr` | 0x1B | `FnPtrSig` | Function pointer |
| `Object` | 0x1C | `CorLibTypeSig` | System.Object |
| `MVar` | 0x1E | `GenericMVar` | Generic method param |
| `CModReqd` | 0x1F | `CModReqdSig` | Required modifier |
| `CModOpt` | 0x20 | `CModOptSig` | Optional modifier |
| `Pinned` | 0x45 | `PinnedSig` | Pinned local |

**Sources:** [src/DotNet/TypeSig.cs:38-53](), [src/DotNet/TypeSig.cs:528-596]()

---

## Summary

The dnlib type system provides a comprehensive representation of .NET types with clear separation of concerns:

- **Type Signatures** (`TypeSig`) represent the compositional structure of types as they appear in signatures
- **Type References** (`TypeRef`, `TypeSpec`, `ExportedType`) represent cross-module type references with resolution capability
- **Member References** (`MemberRef`, `MethodSpec`) represent references to fields and methods
- The **`IType` interface** provides a unified way to work with all type representations

This architecture enables dnlib to faithfully represent the complex type system of .NET metadata while providing a usable API for inspection and manipulation.

For detailed information on specific components, see:
- [Type Signatures (TypeSig Hierarchy)](#5.1)
- [Type References and Specifications](#5.2)
- [Member References](#5.3)

---

# Page: Type Signatures (TypeSig Hierarchy)

# Type Signatures (TypeSig Hierarchy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/ExportedType.cs](src/DotNet/ExportedType.cs)
- [src/DotNet/IType.cs](src/DotNet/IType.cs)
- [src/DotNet/MemberRef.cs](src/DotNet/MemberRef.cs)
- [src/DotNet/MethodSpec.cs](src/DotNet/MethodSpec.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/TypeRef.cs](src/DotNet/TypeRef.cs)
- [src/DotNet/TypeSig.cs](src/DotNet/TypeSig.cs)
- [src/DotNet/TypeSpec.cs](src/DotNet/TypeSpec.cs)

</details>



## Purpose and Scope

This page documents the `TypeSig` class hierarchy, which represents type signatures in the dnlib type system. Type signatures are used in method signatures, field signatures, local variable declarations, and other metadata structures to precisely describe types at the signature level.

For information about type references and definitions, see [Type References and Specifications](#5.2). For member signatures (method, field, property), see [Member References](#5.3). For metadata type definition classes, see [TypeDef: Type Definitions](#4.1).

## Overview

`TypeSig` is the abstract base class for all type signatures in dnlib. Unlike `TypeDef`, `TypeRef`, and `TypeSpec` which are metadata table classes, `TypeSig` instances represent type signatures found in blob signatures stored in the `#Blob` heap. They describe the shape and characteristics of types rather than being references to type definitions.

The `TypeSig` hierarchy is divided into two main categories:
- **Leaf signatures** (`LeafSig`): Terminal nodes that represent complete type information
- **Non-leaf signatures** (`NonLeafSig`): Modifiers or wrappers that point to another `TypeSig` via their `Next` property

**Sources:** [src/DotNet/TypeSig.cs:1-250](), [README.md:229-296]()

## TypeSig Class Hierarchy

The complete hierarchy is documented in the source file header. The following diagram shows the structure:

```mermaid
graph TB
    TypeSig["TypeSig<br/>(abstract base)"]
    
    TypeSig --> LeafSig["LeafSig<br/>(leaf types)"]
    TypeSig --> NonLeafSig["NonLeafSig<br/>(non-leaf types)"]
    
    LeafSig --> TypeDefOrRefSig["TypeDefOrRefSig<br/>(contains ITypeDefOrRef)"]
    LeafSig --> GenericSig["GenericSig<br/>(generic parameters)"]
    LeafSig --> SentinelSig["SentinelSig<br/>(sentinel)"]
    LeafSig --> FnPtrSig["FnPtrSig<br/>(function pointer)"]
    LeafSig --> GenericInstSig["GenericInstSig<br/>(List&lt;T&gt;)"]
    
    TypeDefOrRefSig --> CorLibTypeSig["CorLibTypeSig<br/>(int, string, etc.)"]
    TypeDefOrRefSig --> ClassOrValueTypeSig["ClassOrValueTypeSig<br/>(base class)"]
    
    ClassOrValueTypeSig --> ValueTypeSig["ValueTypeSig<br/>(value types)"]
    ClassOrValueTypeSig --> ClassSig["ClassSig<br/>(reference types)"]
    
    GenericSig --> GenericVar["GenericVar<br/>(type parameter)"]
    GenericSig --> GenericMVar["GenericMVar<br/>(method parameter)"]
    
    NonLeafSig --> PtrSig["PtrSig<br/>(pointer)"]
    NonLeafSig --> ByRefSig["ByRefSig<br/>(by reference)"]
    NonLeafSig --> ArraySigBase["ArraySigBase<br/>(array base)"]
    NonLeafSig --> ModifierSig["ModifierSig<br/>(modifier base)"]
    NonLeafSig --> PinnedSig["PinnedSig<br/>(pinned)"]
    NonLeafSig --> ValueArraySig["ValueArraySig<br/>(unused)"]
    NonLeafSig --> ModuleSig["ModuleSig<br/>(unused)"]
    
    ArraySigBase --> ArraySig["ArraySig<br/>(multi-dimensional)"]
    ArraySigBase --> SZArraySig["SZArraySig<br/>(T[])"]
    
    ModifierSig --> CModReqdSig["CModReqdSig<br/>(required modifier)"]
    ModifierSig --> CModOptSig["CModOptSig<br/>(optional modifier)"]
```

**Sources:** [src/DotNet/TypeSig.cs:7-35]()

## Leaf vs Non-Leaf Type Signatures

### LeafSig - Terminal Type Nodes

`LeafSig` instances have no `Next` property (it returns `null`). They represent the final type in a signature chain. Examples include:

| Class | Element Type | Description |
|-------|-------------|-------------|
| `CorLibTypeSig` | Various (I4, String, etc.) | Core library types like `System.Int32` |
| `ClassSig` | `ElementType.Class` | Reference types |
| `ValueTypeSig` | `ElementType.ValueType` | Value types (structs, enums) |
| `GenericVar` | `ElementType.Var` | Generic type parameter (e.g., `T` in `class Foo<T>`) |
| `GenericMVar` | `ElementType.MVar` | Generic method parameter (e.g., `T` in `void Method<T>()`) |
| `GenericInstSig` | `ElementType.GenericInst` | Generic instance (e.g., `List<int>`) |
| `FnPtrSig` | `ElementType.FnPtr` | Function pointer |
| `SentinelSig` | `ElementType.Sentinel` | Sentinel in vararg signatures |

### NonLeafSig - Type Modifiers and Wrappers

`NonLeafSig` instances always have a `Next` property that points to another `TypeSig`. They form chains to represent complex types:

| Class | Element Type | Description | Example |
|-------|-------------|-------------|---------|
| `PtrSig` | `ElementType.Ptr` | Pointer type | `int*` |
| `ByRefSig` | `ElementType.ByRef` | By-reference type | `ref int` |
| `SZArraySig` | `ElementType.SZArray` | Single-dimension, zero-based array | `int[]` |
| `ArraySig` | `ElementType.Array` | Multi-dimensional array | `int[,]` |
| `CModReqdSig` | `ElementType.CModReqd` | Required custom modifier | Used for calling conventions |
| `CModOptSig` | `ElementType.CModOpt` | Optional custom modifier | Used for calling conventions |
| `PinnedSig` | `ElementType.Pinned` | Pinned local variable | GC-pinned pointer |

**Sources:** [src/DotNet/TypeSig.cs:469-477](), [src/DotNet/TypeSig.cs:907-921]()

## The Next Property Chain

Non-leaf signatures form a linked chain through their `Next` property. Complex types are represented by chaining multiple `TypeSig` instances:

```mermaid
graph LR
    A["byte[]<br/>Representation"] --> B["SZArraySig<br/>Next →"]
    B --> C["CorLibTypeSig<br/>(Byte)<br/>Next = null"]
    
    D["int**<br/>Representation"] --> E["PtrSig<br/>Next →"]
    E --> F["PtrSig<br/>Next →"]
    F --> G["CorLibTypeSig<br/>(Int32)<br/>Next = null"]
    
    H["ref Stream[]<br/>Representation"] --> I["ByRefSig<br/>Next →"]
    I --> J["SZArraySig<br/>Next →"]
    J --> K["ClassSig<br/>(Stream)<br/>Next = null"]
```

**Sources:** [src/DotNet/TypeSig.cs:44-48](), [README.md:268-287]()

## TypeDefOrRefSig Classes

### TypeDefOrRefSig Base Class

`TypeDefOrRefSig` is the base class for type signatures that wrap an `ITypeDefOrRef` instance (a `TypeRef`, `TypeDef`, or `TypeSpec`). It provides properties to access the wrapped type:

| Property | Type | Description |
|----------|------|-------------|
| `TypeDefOrRef` | `ITypeDefOrRef` | The wrapped type reference/definition |
| `TypeRef` | `TypeRef` | The type as `TypeRef` or `null` |
| `TypeDef` | `TypeDef` | The type as `TypeDef` or `null` |
| `TypeSpec` | `TypeSpec` | The type as `TypeSpec` or `null` |

**Sources:** [src/DotNet/TypeSig.cs:479-526]()

### CorLibTypeSig - Core Library Types

`CorLibTypeSig` represents simple types from the core library (mscorlib/System.Runtime). These are accessed through `ModuleDef.CorLibTypes`:

```csharp
// Example usage from client code
TypeSig int32Sig = module.CorLibTypes.Int32;
TypeSig stringSig = module.CorLibTypes.String;
TypeSig objectSig = module.CorLibTypes.Object;
```

Common `CorLibTypeSig` types include: `Void`, `Boolean`, `Char`, `SByte`, `Byte`, `Int16`, `UInt16`, `Int32`, `UInt32`, `Int64`, `UInt64`, `Single`, `Double`, `String`, `Object`, `IntPtr`, `UIntPtr`, `TypedReference`.

**Sources:** [src/DotNet/TypeSig.cs:528-551](), [README.md:246]()

### ClassSig and ValueTypeSig

`ClassSig` and `ValueTypeSig` distinguish between reference types and value types:

```mermaid
graph TB
    ClassOrValueTypeSig["ClassOrValueTypeSig<br/>(base class)"]
    
    ClassOrValueTypeSig --> ClassSig["ClassSig<br/>ElementType.Class<br/>Reference types"]
    ClassOrValueTypeSig --> ValueTypeSig["ValueTypeSig<br/>ElementType.ValueType<br/>Value types"]
    
    ClassSig -.example.-> StreamExample["Stream, Exception<br/>custom classes"]
    ValueTypeSig -.example.-> StructExample["DateTime, Point<br/>structs, enums"]
```

Usage example from README:

```csharp
// Create a Stream[] signature
TypeRef stream = new TypeRefUser(mod, "System.IO", "Stream", 
                                 mod.CorLibTypes.AssemblyRef);
SZArraySig array5 = new SZArraySig(new ClassSig(stream));

// For value types, use ValueTypeSig instead:
// new ValueTypeSig(valueTypeRef)
```

**Sources:** [src/DotNet/TypeSig.cs:553-596](), [README.md:283-286]()

## Generic Type Signatures

### GenericSig - Generic Parameters

`GenericSig` is the base class for generic type and method parameters. It has two subclasses:

| Class | Element Type | Usage |
|-------|-------------|-------|
| `GenericVar` | `ElementType.Var` | Type-level generic parameter (e.g., `T` in `class List<T>`) |
| `GenericMVar` | `ElementType.MVar` | Method-level generic parameter (e.g., `T` in `void Foo<T>()`) |

Key properties:

| Property | Type | Description |
|----------|------|-------------|
| `Number` | `uint` | Zero-based index of the generic parameter |
| `OwnerType` | `TypeDef` | Owner type (for `GenericVar` only) |
| `OwnerMethod` | `MethodDef` | Owner method (for `GenericMVar` only) |
| `GenericParam` | `GenericParam` | The corresponding `GenericParam` metadata instance |

**Sources:** [src/DotNet/TypeSig.cs:598-761]()

### GenericInstSig - Generic Instantiations

`GenericInstSig` represents a generic type instantiation (e.g., `List<int>`, `Dictionary<string, object>`):

```mermaid
graph LR
    ListInt["List&lt;int&gt;<br/>GenericInstSig"]
    
    ListInt --> GenericType["GenericType<br/>ClassSig(List&lt;T&gt;)"]
    ListInt --> GenericArgs["GenericArguments<br/>IList&lt;TypeSig&gt;"]
    
    GenericArgs --> Arg1["[0] CorLibTypeSig<br/>(Int32)"]
```

Example structure for `Dictionary<string, List<int>>`:

| Component | TypeSig Type | Description |
|-----------|-------------|-------------|
| Root | `GenericInstSig` | The instantiated type |
| `GenericType` | `ClassSig` | Points to `Dictionary<TKey, TValue>` |
| `GenericArguments[0]` | `CorLibTypeSig` | `System.String` |
| `GenericArguments[1]` | `GenericInstSig` | `List<int>` |
| `GenericArguments[1].GenericType` | `ClassSig` | Points to `List<T>` |
| `GenericArguments[1].GenericArguments[0]` | `CorLibTypeSig` | `System.Int32` |

**Sources:** [src/DotNet/TypeSig.cs:797-905](), [README.md:252]()

## Pointer and Reference Signatures

### PtrSig - Unmanaged Pointers

`PtrSig` represents unmanaged pointer types (`T*`). It can be chained to create multi-level pointers:

```csharp
// int*
new PtrSig(module.CorLibTypes.Int32)

// int**
new PtrSig(new PtrSig(module.CorLibTypes.Int32))
```

### ByRefSig - Managed References

`ByRefSig` represents managed reference types (the `ref` keyword in C#, `&` in IL):

```csharp
// ref int parameter
new ByRefSig(module.CorLibTypes.Int32)

// ref Stream
new ByRefSig(new ClassSig(streamTypeRef))
```

**Important:** `ByRefSig` is used in:
- Method parameters marked with `ref` or `out`
- Method return types marked with `ref return`
- `this` parameter of value type instance methods (represented as `ref ValueType`)

**Sources:** [src/DotNet/TypeSig.cs:923-953](), [src/DotNet/Emit/Instruction.cs:743-780]()

## Array Signatures

### SZArraySig - Single-Dimension Arrays

`SZArraySig` (Size-Zero-based array) represents the most common array type in .NET: single-dimensional, zero-based arrays (`T[]`):

```csharp
// byte[]
new SZArraySig(module.CorLibTypes.Byte)

// int[][] (array of arrays, not multi-dimensional)
new SZArraySig(new SZArraySig(module.CorLibTypes.Int32))

// Stream[]
new SZArraySig(new ClassSig(streamTypeRef))
```

### ArraySig - Multi-Dimensional Arrays

`ArraySig` represents multi-dimensional arrays with arbitrary dimensions, sizes, and lower bounds:

```csharp
// int[,] (2D array)
new ArraySig(module.CorLibTypes.Int32, 2)

// int[,,] (3D array)
new ArraySig(module.CorLibTypes.Int32, 3)

// int[*] (single-dimension with unspecified lower bound)
new ArraySig(module.CorLibTypes.Int32, 1)
```

Properties:

| Property | Type | Description |
|----------|------|-------------|
| `Rank` | `uint` | Number of dimensions |
| `Sizes` | `IList<uint>` | Size of each dimension (can be empty) |
| `LowerBounds` | `IList<int>` | Lower bound of each dimension (can be empty) |

**Sources:** [src/DotNet/TypeSig.cs:955-1113](), [README.md:271-281]()

### Array Type Comparison

```mermaid
graph TB
    subgraph "SZArraySig - T[]"
        SZ1["int[]<br/>Rank = 1<br/>Lower bound = 0<br/>(implicit)"]
    end
    
    subgraph "ArraySig - T[,] or T[*]"
        MD1["int[,]<br/>Rank = 2<br/>Lower bounds<br/>can vary"]
        MD2["int[*]<br/>Rank = 1<br/>Lower bound<br/>not specified"]
    end
```

**Important:** In C#, `int[]` is always `SZArraySig`, never `ArraySig`. `ArraySig` is only used for multi-dimensional arrays (`int[,]`) or single-dimensional arrays with non-zero lower bounds.

**Sources:** [src/DotNet/TypeSig.cs:258-260](), [README.md:274-281]()

## Modifier Signatures

### CModReqdSig and CModOptSig

Custom modifiers are used to add metadata to types, primarily for interop scenarios and calling conventions:

```mermaid
graph LR
    RetType["Method Return Type<br/>with Calling Convention"]
    
    RetType --> Mod["CModOptSig<br/>(CallConvCdecl)"]
    Mod --> Next["Next →"]
    Next --> Base["CorLibTypeSig<br/>(Int32)"]
```

| Class | Element Type | Description |
|-------|-------------|-------------|
| `CModReqdSig` | `ElementType.CModReqd` | Required modifier - must be understood by the runtime |
| `CModOptSig` | `ElementType.CModOpt` | Optional modifier - can be ignored by the runtime |

Common use case - specifying calling conventions for DllExport:

```csharp
// Specify cdecl calling convention
var type = method.MethodSig.RetType;
type = new CModOptSig(module.CorLibTypes.GetTypeRef(
    "System.Runtime.CompilerServices", "CallConvCdecl"), type);
method.MethodSig.RetType = type;
```

**Sources:** [src/DotNet/TypeSig.cs:1115-1156](), [README.md:199-205]()

### PinnedSig - Pinned Variables

`PinnedSig` marks local variables as pinned, preventing the garbage collector from moving them:

```csharp
// pinned byte[] buffer
new PinnedSig(new SZArraySig(module.CorLibTypes.Byte))
```

This is used when taking the address of a managed object and passing it to unmanaged code.

**Sources:** [src/DotNet/TypeSig.cs:1158-1173]()

## FnPtrSig - Function Pointers

`FnPtrSig` represents function pointer types. It contains a `MethodSig` describing the function signature:

```mermaid
graph TB
    FnPtr["FnPtrSig<br/>ElementType.FnPtr"]
    
    FnPtr --> Sig["Signature<br/>CallingConventionSig"]
    
    Sig --> MethodSig["MethodSig<br/>Contains:<br/>- Return type<br/>- Parameters<br/>- Calling convention"]
```

**Sources:** [src/DotNet/TypeSig.cs:771-795]()

## Key Properties and Methods

### TypeSig Properties

| Property | Type | Description |
|----------|------|-------------|
| `Next` | `TypeSig` | Next signature in chain (null for `LeafSig`) |
| `ElementType` | `ElementType` | The signature's element type |
| `IsValueType` | `bool` | True if this represents a value type |
| `IsPrimitive` | `bool` | True if this is an integer or floating point type |
| `TypeName` | `string` | Simple name of the type |
| `FullName` | `string` | Full name including namespace |
| `Namespace` | `string` | Namespace of the type |
| `ScopeType` | `ITypeDefOrRef` | The type's scope (for assembly/module determination) |
| `ContainsGenericParameter` | `bool` | True if contains `GenericVar` or `GenericMVar` |

**Sources:** [src/DotNet/TypeSig.cs:44-248]()

### Is* Check Properties

The `TypeSig` class provides numerous properties for type checking:

```mermaid
graph TB
    Check["TypeSig Instance"]
    
    Check --> Leaf["Leaf Type Checks"]
    Check --> NonLeaf["Non-Leaf Checks"]
    
    Leaf --> IsCorLibType["IsCorLibType"]
    Leaf --> IsClassSig["IsClassSig"]
    Leaf --> IsValueTypeSig["IsValueTypeSig"]
    Leaf --> IsGenericTypeParameter["IsGenericTypeParameter"]
    Leaf --> IsGenericMethodParameter["IsGenericMethodParameter"]
    Leaf --> IsGenericInstanceType["IsGenericInstanceType"]
    Leaf --> IsFunctionPointer["IsFunctionPointer"]
    Leaf --> IsSentinel["IsSentinel"]
    
    NonLeaf --> IsPointer["IsPointer"]
    NonLeaf --> IsByRef["IsByRef"]
    NonLeaf --> IsSZArray["IsSZArray"]
    NonLeaf --> IsArray["IsArray"]
    NonLeaf --> IsRequiredModifier["IsRequiredModifier"]
    NonLeaf --> IsOptionalModifier["IsOptionalModifier"]
    NonLeaf --> IsPinned["IsPinned"]
```

**Sources:** [src/DotNet/TypeSig.cs:137-240]()

## Helper Extension Methods

The `Extensions` class provides utility methods for working with `TypeSig` instances:

### Removing Modifiers and Pinned Signatures

| Method | Return Type | Description |
|--------|------------|-------------|
| `RemoveModifiers(TypeSig)` | `TypeSig` | Removes all `CModReqdSig` and `CModOptSig` wrappers |
| `RemovePinned(TypeSig)` | `TypeSig` | Removes `PinnedSig` wrapper if present |
| `RemovePinnedAndModifiers(TypeSig)` | `TypeSig` | Removes both pinned and modifier wrappers |

```csharp
// Example: Get the base type without modifiers
TypeSig baseSig = complexSig.RemovePinnedAndModifiers();
```

**Sources:** [src/DotNet/TypeSig.cs:251-290]()

### Type Casting Extensions

These methods safely cast to specific `TypeSig` types after removing wrappers:

| Method | Return Type | Description |
|--------|------------|-------------|
| `ToTypeDefOrRefSig(TypeSig)` | `TypeDefOrRefSig` | Cast to `TypeDefOrRefSig` |
| `ToClassOrValueTypeSig(TypeSig)` | `ClassOrValueTypeSig` | Cast to class or value type |
| `ToValueTypeSig(TypeSig)` | `ValueTypeSig` | Cast to value type |
| `ToClassSig(TypeSig)` | `ClassSig` | Cast to class type |
| `ToGenericSig(TypeSig)` | `GenericSig` | Cast to generic parameter |
| `ToGenericVar(TypeSig)` | `GenericVar` | Cast to type generic parameter |
| `ToGenericMVar(TypeSig)` | `GenericMVar` | Cast to method generic parameter |
| `ToGenericInstSig(TypeSig)` | `GenericInstSig` | Cast to generic instantiation |
| `ToPtrSig(TypeSig)` | `PtrSig` | Cast to pointer |
| `ToByRefSig(TypeSig)` | `ByRefSig` | Cast to by-reference |
| `ToArraySig(TypeSig)` | `ArraySig` | Cast to multi-dimensional array |
| `ToSZArraySig(TypeSig)` | `SZArraySig` | Cast to single-dimensional array |

All methods return `null` if the cast is invalid.

**Sources:** [src/DotNet/TypeSig.cs:292-386]()

### Extracting ITypeDefOrRef

| Method | Return Type | Description |
|--------|------------|-------------|
| `TryGetTypeDefOrRef(TypeSig)` | `ITypeDefOrRef` | Gets the `ITypeDefOrRef` from a `TypeDefOrRefSig` |
| `TryGetTypeRef(TypeSig)` | `TypeRef` | Gets the `TypeRef` if present |
| `TryGetTypeDef(TypeSig)` | `TypeDef` | Gets the `TypeDef` if present (no resolution) |
| `TryGetTypeSpec(TypeSig)` | `TypeSpec` | Gets the `TypeSpec` if present |

**Sources:** [src/DotNet/TypeSig.cs:439-466]()

## Creating TypeSig Instances

### From CorLibTypes

The simplest way to get common type signatures:

```csharp
ModuleDefMD mod = ModuleDefMD.Load("assembly.dll");

TypeSig int32 = mod.CorLibTypes.Int32;
TypeSig string = mod.CorLibTypes.String;
TypeSig obj = mod.CorLibTypes.Object;
TypeSig void = mod.CorLibTypes.Void;
```

**Sources:** [README.md:269-272]()

### Building Complex Types

Examples from README showing how to construct various type signatures:

```csharp
// byte[]
SZArraySig array1 = new SZArraySig(mod.CorLibTypes.Byte);

// int[][]
SZArraySig array2 = new SZArraySig(
    new SZArraySig(mod.CorLibTypes.Int32));

// int[,]
ArraySig array3 = new ArraySig(mod.CorLibTypes.Int32, 2);

// int[*]
ArraySig array4 = new ArraySig(mod.CorLibTypes.Int32, 1);

// Stream[] - reference type requires ClassSig
TypeRef stream = new TypeRefUser(mod, "System.IO", "Stream", 
                                 mod.CorLibTypes.AssemblyRef);
SZArraySig array5 = new SZArraySig(new ClassSig(stream));
```

**Sources:** [README.md:266-287]()

### Converting Between ITypeDefOrRef and TypeSig

Use extension methods for conversions:

```csharp
// ITypeDefOrRef to TypeSig
ITypeDefOrRef typeRef = /* ... */;
TypeSig sig = typeRef.ToTypeSig();

// TypeSig to ITypeDefOrRef (only works for TypeDefOrRefSig)
TypeSig sig = /* ... */;
ITypeDefOrRef type = sig.ToTypeDefOrRef();
```

**Sources:** [README.md:289-295]()

## TypeSig in Method and Field Signatures

Type signatures are used extensively in method and field signatures:

### MethodSig and FieldSig

```mermaid
graph TB
    CallingConventionSig["CallingConventionSig<br/>(base class)"]
    
    CallingConventionSig --> FieldSig["FieldSig<br/>Contains:<br/>- TypeSig Type"]
    CallingConventionSig --> MethodSig["MethodSig<br/>Contains:<br/>- TypeSig RetType<br/>- IList&lt;TypeSig&gt; Params"]
    CallingConventionSig --> PropertySig["PropertySig<br/>Similar to MethodSig"]
    CallingConventionSig --> LocalSig["LocalSig<br/>Contains:<br/>- IList&lt;TypeSig&gt; Locals"]
    CallingConventionSig --> GenericInstMethodSig["GenericInstMethodSig<br/>Contains:<br/>- IList&lt;TypeSig&gt; GenericArguments"]
```

**Sources:** [src/DotNet/CallingConventionSig.cs:1-176]()

### Usage in MemberRef

`MemberRef` uses `CallingConventionSig` which contains `TypeSig` instances:

```csharp
// Field reference
MemberRef fieldRef = new MemberRefUser(module, "myField", 
    new FieldSig(new CorLibTypeSig(...)));

// Method reference
MemberRef methodRef = new MemberRefUser(module, "MyMethod",
    MethodSig.CreateInstance(module.CorLibTypes.Void, 
                             module.CorLibTypes.Int32));
```

**Sources:** [src/DotNet/MemberRef.cs:63-71]()

## TypeSig and ElementType Mapping

Each `TypeSig` subclass corresponds to a specific `ElementType`:

| TypeSig Class | ElementType | Hex Value |
|--------------|-------------|-----------|
| `CorLibTypeSig` (Void) | `ElementType.Void` | 0x01 |
| `CorLibTypeSig` (Boolean) | `ElementType.Boolean` | 0x02 |
| `CorLibTypeSig` (Char) | `ElementType.Char` | 0x03 |
| `CorLibTypeSig` (I1) | `ElementType.I1` | 0x04 |
| `CorLibTypeSig` (U1) | `ElementType.U1` | 0x05 |
| `CorLibTypeSig` (I2) | `ElementType.I2` | 0x06 |
| `CorLibTypeSig` (U2) | `ElementType.U2` | 0x07 |
| `CorLibTypeSig` (I4) | `ElementType.I4` | 0x08 |
| `CorLibTypeSig` (U4) | `ElementType.U4` | 0x09 |
| `CorLibTypeSig` (I8) | `ElementType.I8` | 0x0a |
| `CorLibTypeSig` (U8) | `ElementType.U8` | 0x0b |
| `CorLibTypeSig` (R4) | `ElementType.R4` | 0x0c |
| `CorLibTypeSig` (R8) | `ElementType.R8` | 0x0d |
| `CorLibTypeSig` (String) | `ElementType.String` | 0x0e |
| `PtrSig` | `ElementType.Ptr` | 0x0f |
| `ByRefSig` | `ElementType.ByRef` | 0x10 |
| `ValueTypeSig` | `ElementType.ValueType` | 0x11 |
| `ClassSig` | `ElementType.Class` | 0x12 |
| `GenericVar` | `ElementType.Var` | 0x13 |
| `ArraySig` | `ElementType.Array` | 0x14 |
| `GenericInstSig` | `ElementType.GenericInst` | 0x15 |
| `CorLibTypeSig` (TypedByRef) | `ElementType.TypedByRef` | 0x16 |
| `CorLibTypeSig` (I) | `ElementType.I` | 0x18 |
| `CorLibTypeSig` (U) | `ElementType.U` | 0x19 |
| `FnPtrSig` | `ElementType.FnPtr` | 0x1b |
| `CorLibTypeSig` (Object) | `ElementType.Object` | 0x1c |
| `SZArraySig` | `ElementType.SZArray` | 0x1d |
| `GenericMVar` | `ElementType.MVar` | 0x1e |
| `CModReqdSig` | `ElementType.CModReqd` | 0x1f |
| `CModOptSig` | `ElementType.CModOpt` | 0x20 |
| `SentinelSig` | `ElementType.Sentinel` | 0x41 |
| `PinnedSig` | `ElementType.Pinned` | 0x45 |

**Sources:** [src/DotNet/TypeSig.cs:52-53]()

## Usage in Instruction Operands

Type signatures appear as operands in CIL instructions:

```csharp
// Creating instructions with type operands
Instruction newobjInstr = Instruction.Create(OpCodes.Newobj, constructor);
Instruction boxInstr = Instruction.Create(OpCodes.Box, valueTypeSig.ToTypeDefOrRef());
Instruction ldtokenInstr = Instruction.Create(OpCodes.Ldtoken, typeSig.ToTypeDefOrRef());

// Generic types in instructions
TypeSig listOfInt = new GenericInstSig(
    new ClassSig(listTypeRef),
    module.CorLibTypes.Int32);
Instruction inst = Instruction.Create(OpCodes.Newobj, listConstructor);
```

**Sources:** [src/DotNet/Emit/Instruction.cs:174-192]()

## Working with Generic Types

### Detecting Generic Parameters

```csharp
// Check if a type contains generic parameters
bool hasGenericParams = typeSig.ContainsGenericParameter;

// Get the number of generic arguments
if (typeSig is GenericInstSig gis)
{
    int count = gis.GenericArguments.Count;
    foreach (TypeSig arg in gis.GenericArguments)
    {
        // Process each generic argument
    }
}
```

### Replacing Generic Parameters

To instantiate a generic type signature with concrete types, you need to walk the signature tree and replace `GenericVar` and `GenericMVar` instances with actual types. This is typically done by the `GenericArguments` class or similar utilities in the resolution system.

**Sources:** [src/DotNet/TypeSig.cs:242-245](), [src/DotNet/TypeSpec.cs:44-49]()

## Thread Safety

When `THREAD_SAFE` is defined, `TypeSig` instances can be safely accessed from multiple threads. However, creating and modifying `TypeSig` instances should still be done carefully in multi-threaded scenarios.

**Sources:** [src/DotNet/TypeSig.cs:1-6]()

## Relationship to Other Type System Components

```mermaid
graph TB
    subgraph "Metadata Tables"
        TypeDef["TypeDef<br/>(Table 0x02)"]
        TypeRef["TypeRef<br/>(Table 0x01)"]
        TypeSpec["TypeSpec<br/>(Table 0x1B)"]
    end
    
    subgraph "Type Signatures"
        TypeSig["TypeSig Hierarchy<br/>(Blob signatures)"]
        ClassSig["ClassSig<br/>ValueTypeSig"]
        GenericInstSig["GenericInstSig"]
    end
    
    subgraph "Member Signatures"
        MethodSig["MethodSig"]
        FieldSig["FieldSig"]
        PropertySig["PropertySig"]
    end
    
    TypeSpec -->|"TypeSig property"| TypeSig
    ClassSig -->|"TypeDefOrRef property"| TypeDef
    ClassSig -->|"TypeDefOrRef property"| TypeRef
    GenericInstSig -->|"GenericType property"| ClassSig
    
    MethodSig -->|"RetType property"| TypeSig
    MethodSig -->|"Params list"| TypeSig
    FieldSig -->|"Type property"| TypeSig
    PropertySig -->|"RetType property"| TypeSig
    
    MemberRef["MemberRef"] -->|"Signature property"| MethodSig
    MemberRef -->|"Signature property"| FieldSig
```

For more information on these relationships, see:
- [Type References and Specifications](#5.2) for `TypeRef` and `TypeSpec`
- [Member References](#5.3) for `MemberRef` and method/field signatures
- [TypeDef: Type Definitions](#4.1) for the `TypeDef` class

**Sources:** [src/DotNet/TypeSpec.cs:149-169](), [src/DotNet/MemberRef.cs:63-71](), [src/DotNet/CallingConventionSig.cs:225-275]()

---

# Page: Type References and Specifications

# Type References and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/ExportedType.cs](src/DotNet/ExportedType.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/IType.cs](src/DotNet/IType.cs)
- [src/DotNet/MemberRef.cs](src/DotNet/MemberRef.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/MethodSpec.cs](src/DotNet/MethodSpec.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)
- [src/DotNet/TypeRef.cs](src/DotNet/TypeRef.cs)
- [src/DotNet/TypeSig.cs](src/DotNet/TypeSig.cs)
- [src/DotNet/TypeSpec.cs](src/DotNet/TypeSpec.cs)

</details>



## Purpose and Scope

This page documents the three primary mechanisms for referencing types across module and assembly boundaries: `TypeRef`, `TypeSpec`, and `ExportedType`. These classes enable cross-assembly type references, generic type instantiations, and type forwarding. For information about type signatures used within these references, see [Type Signatures (TypeSig Hierarchy)](#5.1). For information about resolving these references to their definitions, see [Type and Member Resolution](#6.2).

**Sources:** [src/DotNet/TypeRef.cs:11-289](), [src/DotNet/TypeSpec.cs:11-254](), [src/DotNet/ExportedType.cs:11-386]()

---

## Type Reference Class Hierarchy

The `ITypeDefOrRef` interface is the base abstraction for all types that can be referenced in metadata. Three concrete implementations handle different reference scenarios:

```mermaid
graph TB
    ITypeDefOrRef["ITypeDefOrRef<br/>(interface)"]
    TypeDef["TypeDef<br/>Actual type definition"]
    TypeRef["TypeRef<br/>External type reference"]
    TypeSpec["TypeSpec<br/>Generic instantiation"]
    ExportedType["ExportedType<br/>Type forwarding"]
    
    ITypeDefOrRef --> TypeDef
    ITypeDefOrRef --> TypeRef
    ITypeDefOrRef --> TypeSpec
    
    IType["IType<br/>(interface)"]
    IType --> ITypeDefOrRef
    IType --> ExportedType
    
    TypeRef -->|"Resolve()"| TypeDef
    TypeSpec -->|"Resolve()"| TypeDef
    ExportedType -->|"Resolve()"| TypeDef
    
    TypeSpec -->|"contains"| TypeSig["TypeSig<br/>Type signature"]
```

**Sources:** [src/DotNet/ICodedToken.cs:838-844](), [src/DotNet/TypeRef.cs:15](), [src/DotNet/TypeSpec.cs:15](), [src/DotNet/ExportedType.cs:14]()

---

## TypeRef: External Type References

### Overview

`TypeRef` represents a reference to a type defined in another module or assembly. It stores the type's name, namespace, and resolution scope (where to find the type). This is the most common mechanism for referencing types across assembly boundaries.

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `ResolutionScope` | `IResolutionScope` | Where to find the type (`AssemblyRef`, `ModuleRef`, `ModuleDef`, or nested `TypeRef`) |
| `Name` | `UTF8String` | Simple type name |
| `Namespace` | `UTF8String` | Type namespace |
| `FullName` | `string` | Complete name including namespace |
| `DeclaringType` | `TypeRef` | For nested types, the declaring type |
| `Module` | `ModuleDef` | Owner module containing this reference |

**Sources:** [src/DotNet/TypeRef.cs:94-152]()

### Resolution Scope Types

The `ResolutionScope` property determines where the CLR should search for the type definition:

```mermaid
graph LR
    TypeRef["TypeRef"]
    
    AssemblyRef["AssemblyRef<br/>External assembly"]
    ModuleRef["ModuleRef<br/>External module<br/>in same assembly"]
    ModuleDef["ModuleDef<br/>Current module"]
    NestedTypeRef["TypeRef<br/>Declaring type<br/>(for nested types)"]
    
    TypeRef -->|"ResolutionScope"| AssemblyRef
    TypeRef -->|"ResolutionScope"| ModuleRef
    TypeRef -->|"ResolutionScope"| ModuleDef
    TypeRef -->|"ResolutionScope"| NestedTypeRef
```

**Sources:** [src/DotNet/TypeRef.cs:94-112](), [src/DotNet/ICodedToken.cs:838-844]()

### Creating TypeRef Instances

The `TypeRefUser` class provides user-created type references:

```
TypeRefUser(ModuleDef module, UTF8String @namespace, UTF8String name, IResolutionScope resolutionScope)
```

**Example construction pattern:**
- For `System.String` in mscorlib: `new TypeRefUser(module, "System", "String", corlibAssemblyRef)`
- For nested type `Outer.Inner`: `new TypeRefUser(module, "", "Inner", outerTypeRef)`

**Sources:** [src/DotNet/TypeRef.cs:294-329]()

### Resolution Process

Type references resolve to type definitions through the module's resolver:

```mermaid
graph TB
    Client["Client Code"]
    TypeRef["TypeRef instance"]
    Resolve["TypeRef.Resolve()"]
    ModuleContext["ModuleDef.Context"]
    Resolver["IResolver"]
    AssemblyResolver["AssemblyResolver"]
    Assembly["Assembly<br/>containing type"]
    TypeDef["TypeDef<br/>resolved definition"]
    
    Client -->|"calls"| Resolve
    Resolve -->|"uses"| ModuleContext
    ModuleContext -->|"uses"| Resolver
    Resolver -->|"uses"| AssemblyResolver
    AssemblyResolver -->|"loads"| Assembly
    Assembly -->|"returns"| TypeDef
    TypeDef -->|"returned to"| Client
    
    Resolve -->|"returns null<br/>if not found"| Client
```

The resolution process:
1. `TypeRef.Resolve()` or `TypeRef.ResolveThrow()` initiates resolution
2. Uses `module.Context.Resolver.Resolve(this, sourceModule)`
3. `AssemblyResolver` locates the assembly based on `ResolutionScope`
4. Searches for `TypeDef` with matching `Namespace` and `Name`
5. Returns `TypeDef` or `null` (or throws `TypeResolveException`)

**Sources:** [src/DotNet/TypeRef.cs:237-268](), [src/DotNet/ICodedToken.cs:425-445]()

### Nested Type References

Nested types use another `TypeRef` as their `ResolutionScope`:

```
TypeRef outerTypeRef = new TypeRefUser(module, "MyNamespace", "OuterClass", assemblyRef);
TypeRef innerTypeRef = new TypeRefUser(module, "", "InnerClass", outerTypeRef);
```

The `DeclaringType` property provides convenient access: `innerTypeRef.DeclaringType == outerTypeRef`

**Sources:** [src/DotNet/TypeRef.cs:214](), [src/DotNet/TypeRef.cs:275-285]()

---

## TypeSpec: Generic and Complex Types

### Overview

`TypeSpec` wraps a `TypeSig` to represent complex types that cannot be expressed as simple `TypeDef` or `TypeRef` references. This includes generic instantiations, arrays, pointers, and other constructed types.

### When TypeSpec is Used

| Type Pattern | Example | TypeSpec.TypeSig Type |
|--------------|---------|----------------------|
| Generic instantiation | `List<int>` | `GenericInstSig` |
| Array | `int[]` | `SZArraySig` |
| Multi-dimensional array | `int[,]` | `ArraySig` |
| Pointer | `int*` | `PtrSig` |
| By-reference | `ref int` | `ByRefSig` |
| Generic parameter | `T` | `GenericVar` or `GenericMVar` |

**Sources:** [src/DotNet/TypeSpec.cs:151-169]()

### TypeSpec Structure

```mermaid
graph TB
    TypeSpec["TypeSpec"]
    TypeSig["TypeSig<br/>Type signature"]
    GenericInstSig["GenericInstSig<br/>List&lt;int&gt;"]
    SZArraySig["SZArraySig<br/>int[]"]
    PtrSig["PtrSig<br/>int*"]
    ByRefSig["ByRefSig<br/>ref int"]
    GenericType["ClassSig or ValueTypeSig<br/>List&lt;T&gt;"]
    GenericArgs["GenericArguments<br/>[int]"]
    
    TypeSpec -->|"TypeSig property"| TypeSig
    TypeSig -->|"can be"| GenericInstSig
    TypeSig -->|"can be"| SZArraySig
    TypeSig -->|"can be"| PtrSig
    TypeSig -->|"can be"| ByRefSig
    
    GenericInstSig -->|"GenericType"| GenericType
    GenericInstSig -->|"GenericArguments"| GenericArgs
```

**Sources:** [src/DotNet/TypeSpec.cs:151-209](), [src/DotNet/TypeSig.cs:1-249]()

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `TypeSig` | `TypeSig` | The actual type signature |
| `ExtraData` | `byte[]` | Additional bytes after signature (rarely used) |
| `ScopeType` | `ITypeDefOrRef` | The underlying type without modifiers |
| `Module` | `ModuleDef` | Owner module |

**Sources:** [src/DotNet/TypeSpec.cs:151-184]()

### Creating TypeSpec Instances

The `TypeSpecUser` class creates user-defined type specifications:

```
TypeSpecUser(TypeSig typeSig)
```

**Example:** To create a `List<int>` reference:
```
var listGenericType = new ClassSig(listTypeRef);  // List<T>
var intType = module.CorLibTypes.Int32;
var genericInstSig = new GenericInstSig(listGenericType, intType);
var typeSpec = new TypeSpecUser(genericInstSig);
```

**Sources:** [src/DotNet/TypeSpec.cs:259-274]()

### Generic Instance Resolution

When a `TypeSpec` contains a `GenericInstSig`, accessing properties unwraps the generic instance:

- `TypeSpec.ScopeType` returns the generic type (e.g., `List<T>` not `List<int>`)
- `TypeSpec.Module` returns the module of the generic type definition
- `((GenericInstSig)TypeSpec.TypeSig).GenericArguments` provides type arguments

**Sources:** [src/DotNet/TypeSpec.cs:140](), [src/DotNet/ICodedToken.cs:320-323]()

---

## ExportedType: Type Forwarding

### Overview

`ExportedType` implements type forwarding, a mechanism where a type is moved from one assembly to another while maintaining binary compatibility. The original assembly contains an `ExportedType` entry that redirects to the new assembly.

### Type Forwarding Scenario

```mermaid
graph LR
    OldAssembly["AssemblyA v1.0<br/>Contains TypeDef<br/>for MyType"]
    NewAssembly["AssemblyA v2.0<br/>Contains ExportedType<br/>pointing to AssemblyB"]
    TargetAssembly["AssemblyB<br/>Contains TypeDef<br/>for MyType"]
    Client["Client Assembly<br/>References MyType<br/>from AssemblyA"]
    
    OldAssembly -.upgrade.-> NewAssembly
    NewAssembly -->|"Implementation:<br/>AssemblyRef"| TargetAssembly
    Client -->|"TypeRef with<br/>ResolutionScope=AssemblyA"| NewAssembly
    NewAssembly -->|"forwards to"| TargetAssembly
```

**Sources:** [src/DotNet/ExportedType.cs:14-386]()

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `TypeDefId` | `uint` | Original type's token in the forwarded assembly |
| `TypeName` | `UTF8String` | Simple type name |
| `TypeNamespace` | `UTF8String` | Type namespace |
| `Implementation` | `IImplementation` | Where type is forwarded to |
| `Attributes` | `TypeAttributes` | Type visibility and characteristics |

**Sources:** [src/DotNet/ExportedType.cs:153-199]()

### Implementation Types

The `Implementation` property indicates where the type actually exists:

```mermaid
graph TB
    ExportedType["ExportedType"]
    
    AssemblyRef["AssemblyRef<br/>Type moved to<br/>another assembly"]
    FileDef["FileDef<br/>Type in another<br/>module in same assembly"]
    NestedExportedType["ExportedType<br/>Nested forwarded type"]
    
    ExportedType -->|"Implementation"| AssemblyRef
    ExportedType -->|"Implementation"| FileDef
    ExportedType -->|"Implementation"| NestedExportedType
```

**Sources:** [src/DotNet/ExportedType.cs:193-231]()

### Resolution of Forwarded Types

`ExportedType.Resolve()` follows the forwarding chain to find the actual `TypeDef`:

```mermaid
graph TB
    Start["ExportedType.Resolve()"]
    GetImpl["Get Implementation"]
    CheckAssemblyRef{"Implementation is<br/>AssemblyRef?"}
    LoadAssembly["Load target assembly"]
    FindType["Find TypeDef by<br/>Namespace.Name"]
    CheckFileDef{"Implementation is<br/>FileDef?"}
    LoadModule["Load target module"]
    CheckNested{"Implementation is<br/>ExportedType?"}
    RecurseForward["Recursively resolve<br/>forwarding chain"]
    ReturnTypeDef["Return TypeDef"]
    ReturnNull["Return null"]
    
    Start --> GetImpl
    GetImpl --> CheckAssemblyRef
    CheckAssemblyRef -->|"Yes"| LoadAssembly
    CheckAssemblyRef -->|"No"| CheckFileDef
    LoadAssembly --> FindType
    FindType --> ReturnTypeDef
    
    CheckFileDef -->|"Yes"| LoadModule
    CheckFileDef -->|"No"| CheckNested
    LoadModule --> FindType
    
    CheckNested -->|"Yes"| RecurseForward
    CheckNested -->|"No"| ReturnNull
    RecurseForward --> ReturnTypeDef
```

The resolver handles forwarding chains up to a maximum depth to prevent infinite loops.

**Sources:** [src/DotNet/ExportedType.cs:310-356]()

---

## ITypeDefOrRef Interface

### Common Interface

`ITypeDefOrRef` is the base interface implemented by `TypeDef`, `TypeRef`, and `TypeSpec`. This allows polymorphic handling of type references throughout the codebase.

### Interface Members

| Member | Purpose |
|--------|---------|
| `TypeDefOrRefTag` | Coded token tag for metadata encoding |
| `FullName` | Complete type name including namespace |
| `Namespace` | Type namespace string |
| `ScopeType` | Underlying type reference |
| `Module` | Owner module |
| `IsValueType` | Whether type is a value type |

**Sources:** [src/DotNet/ICodedToken.cs:838-844]()

### Conversion to TypeSig

The extension method `ToTypeSig()` converts `ITypeDefOrRef` instances to `TypeSig` for use in signatures:

```
TypeSig typeSig = typeRef.ToTypeSig();
```

The conversion determines whether to create `ClassSig` or `ValueTypeSig` based on the type's characteristics.

**Sources:** [src/DotNet/ICodedToken.cs:197-229]()

---

## Resolution Process Details

### Resolution Flow

```mermaid
graph TB
    TypeRef["TypeRef or ExportedType"]
    HasModule{"Has Module?"}
    GetContext["ModuleDef.Context"]
    GetResolver["Context.Resolver"]
    CallResolve["Resolver.Resolve(typeRef, sourceModule)"]
    CheckScope{"ResolutionScope type?"}
    
    AssemblyRefPath["ResolutionScope is AssemblyRef"]
    ModuleRefPath["ResolutionScope is ModuleRef"]
    ModuleDefPath["ResolutionScope is ModuleDef"]
    TypeRefPath["ResolutionScope is TypeRef"]
    
    ResolveAssembly["AssemblyResolver.Resolve(assemblyRef)"]
    GetTypes["Get all types from assembly"]
    FindMatch["Find TypeDef matching<br/>Namespace and Name"]
    
    ResolveNested["Resolve declaring TypeRef first"]
    SearchNested["Search nested types"]
    
    ReturnTypeDef["Return TypeDef"]
    ReturnNull["Return null"]
    
    TypeRef --> HasModule
    HasModule -->|"No"| ReturnNull
    HasModule -->|"Yes"| GetContext
    GetContext --> GetResolver
    GetResolver --> CallResolve
    CallResolve --> CheckScope
    
    CheckScope --> AssemblyRefPath
    CheckScope --> ModuleRefPath
    CheckScope --> ModuleDefPath
    CheckScope --> TypeRefPath
    
    AssemblyRefPath --> ResolveAssembly
    ResolveAssembly --> GetTypes
    GetTypes --> FindMatch
    FindMatch --> ReturnTypeDef
    FindMatch -.not found.-> ReturnNull
    
    TypeRefPath --> ResolveNested
    ResolveNested --> SearchNested
    SearchNested --> ReturnTypeDef
    SearchNested -.not found.-> ReturnNull
    
    ModuleDefPath --> FindMatch
    ModuleRefPath --> GetTypes
```

**Sources:** [src/DotNet/TypeRef.cs:237-268](), [src/DotNet/ExportedType.cs:310-356]()

### Resolution Methods

Both `TypeRef` and `ExportedType` provide two resolution methods:

| Method | Return Type | Behavior |
|--------|-------------|----------|
| `Resolve()` | `TypeDef` or `null` | Returns null if resolution fails |
| `ResolveThrow()` | `TypeDef` | Throws `TypeResolveException` if resolution fails |

**Sources:** [src/DotNet/TypeRef.cs:237-268](), [src/DotNet/ExportedType.cs:310-356]()

### ResolveTypeDef Extension Method

The `ResolveTypeDef()` extension method provides polymorphic resolution for any `ITypeDefOrRef`:

```
TypeDef typeDef = typeDefOrRef.ResolveTypeDef();
```

This handles `TypeDef` (returns itself), `TypeRef` (calls `Resolve()`), and `TypeSpec` (resolves `ScopeType` then resolves that).

**Sources:** [src/DotNet/ICodedToken.cs:425-445]()

---

## Nested Types and Resolution Scopes

### Nested Type Representation

Nested types are represented differently depending on whether they are definitions or references:

| Scenario | Representation |
|----------|----------------|
| Nested `TypeDef` | `TypeDef.DeclaringType` points to outer `TypeDef` |
| Nested `TypeRef` | `TypeRef.ResolutionScope` points to outer `TypeRef` |
| Nested `ExportedType` | `ExportedType.Implementation` points to outer `ExportedType` |

**Sources:** [src/DotNet/TypeRef.cs:214](), [src/DotNet/TypeDef.cs:352-370](), [src/DotNet/ExportedType.cs:248-263]()

### Nested TypeRef Resolution

```mermaid
graph TB
    InnerTypeRef["TypeRef for Outer.Inner"]
    GetScope["Get ResolutionScope"]
    IsTypeRef{"ResolutionScope<br/>is TypeRef?"}
    OuterTypeRef["TypeRef for Outer"]
    ResolveOuter["Resolve outer TypeRef"]
    OuterTypeDef["TypeDef for Outer"]
    SearchNested["Search NestedTypes"]
    InnerTypeDef["TypeDef for Inner"]
    ResolveNormal["Normal resolution<br/>(non-nested)"]
    
    InnerTypeRef --> GetScope
    GetScope --> IsTypeRef
    IsTypeRef -->|"Yes"| OuterTypeRef
    IsTypeRef -->|"No"| ResolveNormal
    OuterTypeRef --> ResolveOuter
    ResolveOuter --> OuterTypeDef
    OuterTypeDef --> SearchNested
    SearchNested --> InnerTypeDef
```

The `GetNonNestedTypeRef()` helper method walks the chain to find the top-level `TypeRef`.

**Sources:** [src/DotNet/TypeRef.cs:275-285]()

### IResolutionScope Interface

The `IResolutionScope` interface is implemented by all types that can serve as resolution scopes:

- `ModuleDef` - Current module
- `ModuleRef` - Reference to another module in the same assembly
- `AssemblyRef` - Reference to an external assembly
- `TypeRef` - For nested types

**Sources:** [src/DotNet/TypeRef.cs:94-112]()

---

## Summary Table

| Class | Purpose | Key Property | Resolves To |
|-------|---------|--------------|-------------|
| `TypeRef` | External type reference | `ResolutionScope`, `Name`, `Namespace` | `TypeDef` via `Resolve()` |
| `TypeSpec` | Generic/complex type | `TypeSig` | `TypeDef` (of `ScopeType`) |
| `ExportedType` | Type forwarding | `Implementation`, `TypeName` | `TypeDef` via forwarding chain |

All three implement `ITypeDefOrRef` (or `IType` for `ExportedType`) and provide resolution methods to locate the actual `TypeDef` definition.

**Sources:** [src/DotNet/TypeRef.cs:11-289](), [src/DotNet/TypeSpec.cs:11-254](), [src/DotNet/ExportedType.cs:11-386]()

---

# Page: Member References

# Member References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/ExportedType.cs](src/DotNet/ExportedType.cs)
- [src/DotNet/IType.cs](src/DotNet/IType.cs)
- [src/DotNet/MemberRef.cs](src/DotNet/MemberRef.cs)
- [src/DotNet/MethodSpec.cs](src/DotNet/MethodSpec.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/TypeRef.cs](src/DotNet/TypeRef.cs)
- [src/DotNet/TypeSig.cs](src/DotNet/TypeSig.cs)
- [src/DotNet/TypeSpec.cs](src/DotNet/TypeSpec.cs)

</details>



## Purpose and Scope

This page documents **member references**, which are references to fields and methods that may be defined in other assemblies or modules. Member references enable cross-assembly method calls and field accesses without requiring the full definition to be present in the referencing module.

This page covers:
- `MemberRef` class for field and method references
- `MethodSpec` class for generic method instantiations  
- Calling convention signatures (`MethodSig`, `FieldSig`, `PropertySig`)
- Creating and resolving member references

For information about type references, see [Type References and Specifications](#5.2). For information about member definitions (`MethodDef`, `FieldDef`), see [Type and Member Definitions](#4).

---

## Member Reference Architecture

Member references in dnlib represent references to fields and methods that are stored in the `MemberRef` metadata table, and generic method instantiations stored in the `MethodSpec` table. These are distinct from member *definitions* which contain the actual implementation.

### Class Hierarchy

```mermaid
graph TB
    IHasCustomAttribute["IHasCustomAttribute"]
    IMethodDefOrRef["IMethodDefOrRef"]
    IField["IField"]
    IMethod["IMethod"]
    
    MemberRef["MemberRef<br/>Field/Method Reference"]
    MethodSpec["MethodSpec<br/>Generic Method Instantiation"]
    
    MemberRef -->|implements| IHasCustomAttribute
    MemberRef -->|implements| IMethodDefOrRef
    MemberRef -->|implements| IField
    MethodSpec -->|implements| IHasCustomAttribute
    MethodSpec -->|implements| IMethod
    
    MemberRefUser["MemberRefUser<br/>User-created"]
    MemberRefMD["MemberRefMD<br/>From metadata"]
    MethodSpecUser["MethodSpecUser<br/>User-created"]
    MethodSpecMD["MethodSpecMD<br/>From metadata"]
    
    MemberRef --> MemberRefUser
    MemberRef --> MemberRefMD
    MethodSpec --> MethodSpecUser
    MethodSpec --> MethodSpecMD
    
    IMemberRefParent["IMemberRefParent<br/>Declaring Type"]
    CallingConventionSig["CallingConventionSig<br/>Signature"]
    
    MemberRef -->|has| IMemberRefParent
    MemberRef -->|has| CallingConventionSig
    MethodSpec -->|has| IMethodDefOrRef
    MethodSpec -->|has| CallingConventionSig
```

**Sources:** [src/DotNet/MemberRef.cs:1-516](), [src/DotNet/MethodSpec.cs:1-258]()

---

## MemberRef: Field and Method References

The `MemberRef` class represents a reference to a field or method that may be defined in another assembly. It corresponds to a row in the `MemberRef` metadata table.

### MemberRef Structure

```mermaid
graph LR
    MemberRef["MemberRef"]
    
    Class["Class<br/>IMemberRefParent<br/>TypeRef/TypeDef/TypeSpec/MethodDef/ModuleRef"]
    Name["Name<br/>UTF8String"]
    Signature["Signature<br/>CallingConventionSig"]
    
    MethodSig["MethodSig<br/>Method signature"]
    FieldSig["FieldSig<br/>Field signature"]
    
    MemberRef --> Class
    MemberRef --> Name
    MemberRef --> Signature
    
    Signature -.method ref.-> MethodSig
    Signature -.field ref.-> FieldSig
    
    CustomAttributes["CustomAttributes"]
    MemberRef --> CustomAttributes
```

**Sources:** [src/DotNet/MemberRef.cs:14-389]()

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Class` | `IMemberRefParent` | The declaring type or method (TypeRef, TypeDef, TypeSpec, MethodDef, ModuleRef) |
| `Name` | `UTF8String` | The name of the field or method |
| `Signature` | `CallingConventionSig` | The signature (MethodSig for methods, FieldSig for fields) |
| `DeclaringType` | `ITypeDefOrRef` | Computed declaring type from Class |
| `IsMethodRef` | `bool` | True if this is a method reference (MethodSig != null) |
| `IsFieldRef` | `bool` | True if this is a field reference (FieldSig != null) |

**Sources:** [src/DotNet/MemberRef.cs:43-199]()

### Creating Field References

```mermaid
graph LR
    Create["Create Field Reference"]
    
    Module["ModuleDef"]
    Name["UTF8String<br/>Field name"]
    FieldSig["FieldSig<br/>Type signature"]
    Class["IMemberRefParent<br/>Declaring type"]
    
    MemberRefUser["MemberRefUser<br/>Field reference"]
    
    Create --> Module
    Create --> Name
    Create --> FieldSig
    Create --> Class
    
    Module --> MemberRefUser
    Name --> MemberRefUser
    FieldSig --> MemberRefUser
    Class --> MemberRefUser
```

Example: Creating a field reference to `int MyClass.MyField`:

```csharp
// Get or create the declaring type reference
TypeRef declaringType = new TypeRefUser(module, "MyNamespace", "MyClass", module.CorLibTypes.AssemblyRef);

// Create the field signature (int)
FieldSig fieldSig = new FieldSig(module.CorLibTypes.Int32);

// Create the field reference
MemberRef fieldRef = new MemberRefUser(module, "MyField", fieldSig, declaringType);
```

**Sources:** [src/DotNet/MemberRef.cs:417-433](), [README.md:319]()

### Creating Method References

Example: Creating a method reference to `void MyClass.MyMethod(string)`:

```csharp
// Get or create the declaring type reference
TypeRef declaringType = new TypeRefUser(module, "MyNamespace", "MyClass", module.CorLibTypes.AssemblyRef);

// Create the method signature (instance method, void return, string parameter)
MethodSig methodSig = MethodSig.CreateInstance(module.CorLibTypes.Void, module.CorLibTypes.String);

// Create the method reference
MemberRef methodRef = new MemberRefUser(module, "MyMethod", methodSig, declaringType);
```

**Sources:** [src/DotNet/MemberRef.cs:435-457](), [README.md:319]()

### IMemberRefParent Types

The `Class` property can reference different types of parents:

```mermaid
graph TB
    IMemberRefParent["IMemberRefParent"]
    
    TypeRef["TypeRef<br/>Reference to external type"]
    TypeDef["TypeDef<br/>Type in current module"]
    TypeSpec["TypeSpec<br/>Generic instantiation"]
    MethodDef["MethodDef<br/>Vararg method"]
    ModuleRef["ModuleRef<br/>Global method/field"]
    
    IMemberRefParent --> TypeRef
    IMemberRefParent --> TypeDef
    IMemberRefParent --> TypeSpec
    IMemberRefParent --> MethodDef
    IMemberRefParent --> ModuleRef
    
    TypeRef -.resolves to.-> ExternalType["Type in another assembly"]
    TypeSpec -.represents.-> GenericInst["List&lt;int&gt;"]
    MethodDef -.used for.-> VarArg["Vararg sentinel parameters"]
    ModuleRef -.refers to.-> GlobalMethod["&lt;Module&gt;.GlobalMethod"]
```

**Sources:** [src/DotNet/MemberRef.cs:46-159]()

### Resolution

MemberRef instances can be resolved to their actual definitions:

```mermaid
graph LR
    MemberRef["MemberRef"]
    Resolve["Resolve"]
    
    IMemberForwarded["IMemberForwarded"]
    MethodDef["MethodDef<br/>Resolved method"]
    FieldDef["FieldDef<br/>Resolved field"]
    
    MemberRef --> Resolve
    Resolve --> IMemberForwarded
    IMemberForwarded -.if method.-> MethodDef
    IMemberForwarded -.if field.-> FieldDef
    
    Resolver["module.Context.Resolver"]
    Resolve -.uses.-> Resolver
```

Example:

```csharp
// Resolve a member reference
IMemberForwarded resolved = memberRef.Resolve();

// Check what was resolved
if (resolved is MethodDef methodDef) {
    // It's a method
}
else if (resolved is FieldDef fieldDef) {
    // It's a field
}

// Or use specific resolve methods
MethodDef method = memberRef.ResolveMethod();
FieldDef field = memberRef.ResolveField();
```

**Sources:** [src/DotNet/MemberRef.cs:310-367](), [README.md:398-424]()

---

## MethodSpec: Generic Method Instantiations

The `MethodSpec` class represents a generic method instantiation. For example, if you have a generic method `void Print<T>(T value)`, a `MethodSpec` would represent a specific instantiation like `Print<int>` or `Print<string>`.

### MethodSpec Structure

```mermaid
graph LR
    MethodSpec["MethodSpec"]
    
    Method["Method<br/>IMethodDefOrRef<br/>Generic method definition"]
    Instantiation["Instantiation<br/>GenericInstMethodSig"]
    
    MethodSpec --> Method
    MethodSpec --> Instantiation
    
    GenericArgs["GenericArguments<br/>List&lt;TypeSig&gt;<br/>Actual type arguments"]
    Instantiation --> GenericArgs
    
    Example["Example:<br/>Method: List&lt;T&gt;.Add(T)<br/>GenericArgs: [String]<br/>Result: List&lt;String&gt;.Add(String)"]
    
    MethodSpec -.example.-> Example
```

**Sources:** [src/DotNet/MethodSpec.cs:14-173]()

### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `Method` | `IMethodDefOrRef` | The generic method definition (MethodDef or MemberRef) |
| `Instantiation` | `CallingConventionSig` | The instantiation signature |
| `GenericInstMethodSig` | `GenericInstMethodSig` | Typed access to the instantiation (same as Instantiation) |
| `Name` | `UTF8String` | The method name (from Method) |
| `DeclaringType` | `ITypeDefOrRef` | The declaring type (from Method) |

**Sources:** [src/DotNet/MethodSpec.cs:33-154]()

### Creating Generic Method Instantiations

```mermaid
graph TB
    Create["Create MethodSpec"]
    
    GenericMethod["Generic Method<br/>MethodDef or MemberRef"]
    TypeArgs["Type Arguments<br/>List&lt;TypeSig&gt;"]
    
    GenericInstMethodSig["GenericInstMethodSig"]
    MethodSpecUser["MethodSpecUser"]
    
    Create --> GenericMethod
    Create --> TypeArgs
    
    GenericMethod --> GenericInstMethodSig
    TypeArgs --> GenericInstMethodSig
    
    GenericInstMethodSig --> MethodSpecUser
    GenericMethod --> MethodSpecUser
```

Example: Creating a reference to `List<int>.Add(int)`:

```csharp
// Get List<T> type reference
TypeRef listTypeRef = new TypeRefUser(module, "System.Collections.Generic", "List`1", module.CorLibTypes.AssemblyRef);
ClassSig listTypeSig = new ClassSig(listTypeRef);

// Create List<int> generic instantiation
GenericInstSig listOfInt = new GenericInstSig(listTypeSig, module.CorLibTypes.Int32);
TypeSpec listOfIntSpec = new TypeSpecUser(listOfInt);

// Create reference to Add(T) method
MethodSig addSig = MethodSig.CreateInstance(module.CorLibTypes.Void, new GenericMVar(0));
MemberRef addMethod = new MemberRefUser(module, "Add", addSig, listOfIntSpec);

// This is already instantiated via the TypeSpec, but if you need a MethodSpec for a generic method parameter:
// GenericInstMethodSig genSig = new GenericInstMethodSig(module.CorLibTypes.Int32);
// MethodSpec methodSpec = new MethodSpecUser(addMethod, genSig);
```

**Sources:** [src/DotNet/MethodSpec.cs:178-202]()

### MethodSpec Full Name Format

The `FullName` property of `MethodSpec` includes both type and method generic arguments:

Format: `ReturnType DeclaringType<TypeGenArgs>::MethodName<MethodGenArgs>(Parameters)`

Example: `void System.Collections.Generic.List<System.Int32>::Sort<System.String>()`

**Sources:** [src/DotNet/MethodSpec.cs:136-154]()

---

## Calling Convention Signatures

Calling convention signatures define the signature of fields, methods, and properties. They form a hierarchy with `CallingConventionSig` as the base class.

### Signature Hierarchy

```mermaid
graph TB
    CallingConventionSig["CallingConventionSig<br/>Base class"]
    
    FieldSig["FieldSig<br/>Field signature"]
    MethodBaseSig["MethodBaseSig<br/>Method-like signatures"]
    LocalSig["LocalSig<br/>Local variable signature"]
    GenericInstMethodSig["GenericInstMethodSig<br/>Generic method instantiation"]
    
    MethodSig["MethodSig<br/>Method signature"]
    PropertySig["PropertySig<br/>Property signature"]
    
    CallingConventionSig --> FieldSig
    CallingConventionSig --> MethodBaseSig
    CallingConventionSig --> LocalSig
    CallingConventionSig --> GenericInstMethodSig
    
    MethodBaseSig --> MethodSig
    MethodBaseSig --> PropertySig
```

**Sources:** [src/DotNet/CallingConventionSig.cs:1-16]()

### CallingConventionSig Properties

All calling convention signatures share these properties:

| Property | Type | Description |
|----------|------|-------------|
| `CallingConvention` | `CallingConvention` enum | The calling convention flags |
| `HasThis` | `bool` | True if there's an implicit 'this' parameter |
| `ExplicitThis` | `bool` | True if there's an explicit 'this' parameter |
| `Generic` | `bool` | True if the method is generic |
| `ExtraData` | `byte[]` | Extra data found after the signature |

**Sources:** [src/DotNet/CallingConventionSig.cs:21-176]()

### FieldSig: Field Signatures

`FieldSig` represents the signature of a field:

```mermaid
graph LR
    FieldSig["FieldSig"]
    Type["Type<br/>TypeSig<br/>Field type"]
    
    FieldSig --> Type
    
    Example1["Example: int field<br/>Type = CorLibTypes.Int32"]
    Example2["Example: string[] field<br/>Type = SZArraySig<br/>(CorLibTypes.String)"]
    
    FieldSig -.examples.-> Example1
    FieldSig -.examples.-> Example2
```

Creating a field signature:

```csharp
// int field
FieldSig intFieldSig = new FieldSig(module.CorLibTypes.Int32);

// string[] field
TypeSig stringArrayType = new SZArraySig(module.CorLibTypes.String);
FieldSig arrayFieldSig = new FieldSig(stringArrayType);
```

**Sources:** [src/DotNet/CallingConventionSig.cs:178-223]()

### MethodSig: Method Signatures

`MethodSig` represents the signature of a method:

```mermaid
graph TB
    MethodSig["MethodSig"]
    
    CallingConvention["CallingConvention<br/>HasThis, Generic, etc."]
    RetType["RetType<br/>TypeSig<br/>Return type"]
    Params["Params<br/>List&lt;TypeSig&gt;<br/>Parameter types"]
    GenParamCount["GenParamCount<br/>uint<br/>Generic parameter count"]
    ParamsAfterSentinel["ParamsAfterSentinel<br/>List&lt;TypeSig&gt;<br/>Vararg parameters"]
    
    MethodSig --> CallingConvention
    MethodSig --> RetType
    MethodSig --> Params
    MethodSig --> GenParamCount
    MethodSig --> ParamsAfterSentinel
```

**Sources:** [src/DotNet/CallingConventionSig.cs:225-275](), [src/DotNet/CallingConventionSig.cs:277-485]()

### Creating Method Signatures

MethodSig provides static factory methods for common scenarios:

```mermaid
graph TB
    Create["Create Method Signature"]
    
    Static["Static method<br/>CreateStatic"]
    Instance["Instance method<br/>CreateInstance"]
    StaticGeneric["Static generic<br/>CreateStaticGeneric"]
    InstanceGeneric["Instance generic<br/>CreateInstanceGeneric"]
    
    Create --> Static
    Create --> Instance
    Create --> StaticGeneric
    Create --> InstanceGeneric
    
    RetType["Return type"]
    ArgTypes["Argument types"]
    GenCount["Generic param count"]
    
    Static --> RetType
    Static --> ArgTypes
    Instance --> RetType
    Instance --> ArgTypes
    StaticGeneric --> RetType
    StaticGeneric --> ArgTypes
    StaticGeneric --> GenCount
    InstanceGeneric --> RetType
    InstanceGeneric --> ArgTypes
    InstanceGeneric --> GenCount
```

Examples:

```csharp
// Static method: static int Add(int, int)
MethodSig addSig = MethodSig.CreateStatic(
    module.CorLibTypes.Int32,
    module.CorLibTypes.Int32,
    module.CorLibTypes.Int32
);

// Instance method: string ToString()
MethodSig toStringSig = MethodSig.CreateInstance(module.CorLibTypes.String);

// Generic static method: static T Create<T>()
MethodSig createSig = MethodSig.CreateStaticGeneric(1, new GenericMVar(0));

// Generic instance method: void Add<T>(T item)
MethodSig genericAddSig = MethodSig.CreateInstanceGeneric(
    1,
    module.CorLibTypes.Void,
    new GenericMVar(0)
);
```

**Sources:** [src/DotNet/CallingConventionSig.cs:292-485]()

### PropertySig: Property Signatures

`PropertySig` is similar to `MethodSig` but for properties:

```mermaid
graph LR
    PropertySig["PropertySig"]
    
    HasThis["HasThis<br/>Instance or static"]
    RetType["RetType<br/>TypeSig<br/>Property type"]
    Params["Params<br/>List&lt;TypeSig&gt;<br/>Indexer parameters"]
    
    PropertySig --> HasThis
    PropertySig --> RetType
    PropertySig --> Params
    
    Example["Example: int this[string key]<br/>RetType: Int32<br/>Params: [String]"]
    PropertySig -.example.-> Example
```

**Sources:** [src/DotNet/CallingConventionSig.cs:487-532]()

---

## Using Member References in IL Instructions

Member references are commonly used as operands in CIL instructions for field and method operations.

### Field References in Instructions

```mermaid
graph LR
    Instruction["Instruction"]
    OpCode["OpCode"]
    Operand["Operand<br/>IField"]
    
    Instruction --> OpCode
    Instruction --> Operand
    
    MemberRef["MemberRef<br/>Field reference"]
    FieldDef["FieldDef<br/>Field definition"]
    
    Operand -.can be.-> MemberRef
    Operand -.can be.-> FieldDef
    
    ldsfld["ldsfld<br/>Load static field"]
    ldfld["ldfld<br/>Load instance field"]
    stsfld["stsfld<br/>Store static field"]
    stfld["stfld<br/>Store instance field"]
    
    OpCode -.examples.-> ldsfld
    OpCode -.examples.-> ldfld
    OpCode -.examples.-> stsfld
    OpCode -.examples.-> stfld
```

Example: Creating a field load instruction:

```csharp
// Create field reference
MemberRef fieldRef = new MemberRefUser(module, "MyField", fieldSig, declaringType);

// Create instruction
Instruction loadInstr = Instruction.Create(OpCodes.Ldfld, fieldRef);
```

**Sources:** [src/DotNet/Emit/Instruction.cs:206-215](), [README.md:319]()

### Method References in Instructions

```mermaid
graph LR
    Instruction["Instruction"]
    OpCode["OpCode"]
    Operand["Operand<br/>IMethod"]
    
    Instruction --> OpCode
    Instruction --> Operand
    
    MethodDef["MethodDef<br/>Method definition"]
    MemberRef["MemberRef<br/>Method reference"]
    MethodSpec["MethodSpec<br/>Generic instantiation"]
    
    Operand -.can be.-> MethodDef
    Operand -.can be.-> MemberRef
    Operand -.can be.-> MethodSpec
    
    call["call<br/>Call method"]
    callvirt["callvirt<br/>Virtual call"]
    newobj["newobj<br/>Create instance"]
    
    OpCode -.examples.-> call
    OpCode -.examples.-> callvirt
    OpCode -.examples.-> newobj
```

Example: Creating a method call instruction:

```csharp
// Create method reference
MemberRef methodRef = new MemberRefUser(module, "DoSomething", methodSig, declaringType);

// Create call instruction
Instruction callInstr = Instruction.Create(OpCodes.Call, methodRef);

// For generic method instantiation
MethodSpec methodSpec = new MethodSpecUser(methodRef, genericInstSig);
Instruction genericCallInstr = Instruction.Create(OpCodes.Call, methodSpec);
```

**Sources:** [src/DotNet/Emit/Instruction.cs:217-227](), [README.md:319-340]()

### calli Instruction with MethodSig

The `calli` instruction uses a `MethodSig` directly as its operand (not a method reference):

```csharp
// Create a method signature for the indirect call
MethodSig calliSig = MethodSig.CreateStatic(
    module.CorLibTypes.Void,
    module.CorLibTypes.Int32
);

// Create calli instruction
Instruction calliInstr = Instruction.Create(OpCodes.Calli, calliSig);
```

**Sources:** [src/DotNet/Emit/Instruction.cs:242-251]()

---

## Member Reference Resolution Flow

Member references must be resolved to their definitions when you need to inspect or modify the actual implementation.

### Resolution Process

```mermaid
graph TB
    MemberRef["MemberRef"]
    Resolve["Resolve()"]
    
    ModuleContext["module.Context"]
    Resolver["Resolver"]
    
    MemberRef --> Resolve
    Resolve --> ModuleContext
    ModuleContext --> Resolver
    
    ResolveDeclaringType["1. Resolve declaring type"]
    FindMember["2. Find member in type"]
    MatchSignature["3. Match signature"]
    
    Resolver --> ResolveDeclaringType
    ResolveDeclaringType --> FindMember
    FindMember --> MatchSignature
    
    IMemberForwarded["IMemberForwarded"]
    MethodDef["MethodDef"]
    FieldDef["FieldDef"]
    
    MatchSignature --> IMemberForwarded
    IMemberForwarded -.if method.-> MethodDef
    IMemberForwarded -.if field.-> FieldDef
    
    NotFound["null<br/>if not found"]
    MatchSignature -.on failure.-> NotFound
```

**Sources:** [src/DotNet/MemberRef.cs:310-367](), [README.md:398-424]()

### Resolution Example

```csharp
// Setup module context with resolver
ModuleContext modCtx = ModuleDef.CreateModuleContext();
module.Context = modCtx;

// Add module to assembly resolver cache
((AssemblyResolver)module.Context.AssemblyResolver).AddToCache(module);

// Create a member reference
TypeRef typeRef = new TypeRefUser(module, "System", "Console", module.CorLibTypes.AssemblyRef);
MethodSig sig = MethodSig.CreateStatic(module.CorLibTypes.Void, module.CorLibTypes.String);
MemberRef writeLineRef = new MemberRefUser(module, "WriteLine", sig, typeRef);

// Resolve the method reference
MethodDef writeLineDef = writeLineRef.ResolveMethod();

if (writeLineDef != null) {
    // Successfully resolved
    Console.WriteLine($"Resolved to: {writeLineDef.FullName}");
    // Can now access method body, parameters, etc.
}
```

**Sources:** [src/DotNet/MemberRef.cs:351-367](), [README.md:398-424]()

### DeclaringType Computation

The `DeclaringType` property of `MemberRef` is computed from the `Class` property:

```mermaid
graph TB
    Class["Class<br/>IMemberRefParent"]
    
    TypeDefOrRef["ITypeDefOrRef<br/>TypeRef/TypeDef/TypeSpec"]
    MethodDef["MethodDef<br/>Get DeclaringType"]
    ModuleRef["ModuleRef<br/>Create global TypeRef"]
    
    Class --> TypeDefOrRef
    Class --> MethodDef
    Class --> ModuleRef
    
    DirectReturn["Return directly"]
    GetFromMethod["Return method.DeclaringType"]
    CreateGlobal["Create &lt;Module&gt; TypeRef"]
    
    TypeDefOrRef --> DirectReturn
    MethodDef --> GetFromMethod
    ModuleRef --> CreateGlobal
```

**Sources:** [src/DotNet/MemberRef.cs:114-159]()

---

## IMemberRef Interface Hierarchy

Both member references and definitions implement common interfaces:

```mermaid
graph TB
    IMemberRef["IMemberRef<br/>Base interface"]
    
    IField["IField<br/>Field members"]
    IMethod["IMethod<br/>Method members"]
    
    FieldDef["FieldDef<br/>Field definition"]
    MemberRefField["MemberRef<br/>Field reference"]
    
    MethodDef["MethodDef<br/>Method definition"]
    MemberRefMethod["MemberRef<br/>Method reference"]
    MethodSpec["MethodSpec<br/>Generic method"]
    
    IMemberRef --> IField
    IMemberRef --> IMethod
    
    IField --> FieldDef
    IField --> MemberRefField
    
    IMethod --> MethodDef
    IMethod --> MemberRefMethod
    IMethod --> MethodSpec
    
    IsField["IsField property"]
    IsTypeRef["IsTypeRef property"]
    IsMethodDef["IsMethodDef property"]
    IsMemberRef["IsMemberRef property"]
    
    IMemberRef -.has flags.-> IsField
    IMemberRef -.has flags.-> IsTypeRef
    IMemberRef -.has flags.-> IsMethodDef
    IMemberRef -.has flags.-> IsMemberRef
```

The `IMemberRef` interface provides boolean properties to identify the concrete type:

| Property | Returns true for |
|----------|-----------------|
| `IsField` | Field definitions and field references |
| `IsTypeRef` | TypeRef instances |
| `IsTypeDef` | TypeDef instances |
| `IsMethodDef` | Method definitions |
| `IsMemberRef` | MemberRef instances |
| `IsMethodSpec` | MethodSpec instances |
| `IsFieldDef` | Field definitions |

**Sources:** [src/DotNet/MemberRef.cs:161-173](), [src/DotNet/MethodSpec.cs:156-168]()

---

## Summary

Member references provide the mechanism for cross-assembly field and method access in .NET:

1. **MemberRef** represents references to fields and methods, stored in the MemberRef metadata table
2. **MethodSpec** represents generic method instantiations, stored in the MethodSpec metadata table  
3. **Calling convention signatures** (MethodSig, FieldSig, PropertySig) define the type signatures of members
4. Member references can be resolved to their definitions using the module's resolver
5. Member references are used as operands in CIL instructions for field and method operations

Key differences from definitions:
- References contain only signatures, not implementations
- References may point to external assemblies
- References require resolution to access full member details
- References are lighter weight and used for cross-module dependencies

**Sources:** [src/DotNet/MemberRef.cs:1-516](), [src/DotNet/MethodSpec.cs:1-258](), [src/DotNet/CallingConventionSig.cs:1-532]()

---

# Page: Resolution and Import System

# Resolution and Import System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyNameComparer.cs](src/DotNet/AssemblyNameComparer.cs)
- [src/DotNet/AssemblyResolver.cs](src/DotNet/AssemblyResolver.cs)
- [src/DotNet/IAssemblyResolver.cs](src/DotNet/IAssemblyResolver.cs)
- [src/DotNet/IResolver.cs](src/DotNet/IResolver.cs)
- [src/DotNet/ITypeDefFinder.cs](src/DotNet/ITypeDefFinder.cs)
- [src/DotNet/Importer.cs](src/DotNet/Importer.cs)
- [src/DotNet/NullResolver.cs](src/DotNet/NullResolver.cs)
- [src/DotNet/Pdb/Managed/DbiModule.cs](src/DotNet/Pdb/Managed/DbiModule.cs)
- [src/DotNet/Pdb/Managed/DbiNamespace.cs](src/DotNet/Pdb/Managed/DbiNamespace.cs)
- [src/DotNet/ReflectionExtensions.cs](src/DotNet/ReflectionExtensions.cs)
- [src/DotNet/Resolver.cs](src/DotNet/Resolver.cs)
- [src/DotNet/SigComparer.cs](src/DotNet/SigComparer.cs)
- [src/DotNet/TypeDefFinder.cs](src/DotNet/TypeDefFinder.cs)
- [src/DotNet/Utils.cs](src/DotNet/Utils.cs)
- [src/DotNet/Writer/DataWriter.cs](src/DotNet/Writer/DataWriter.cs)

</details>



The Resolution and Import System is the core infrastructure that enables dnlib to find type and member definitions across assembly boundaries and to convert `System.Reflection` types into dnlib's metadata model. This system consists of four main subsystems: assembly resolution (locating assemblies on disk), type/member resolution (finding definitions from references), signature comparison (determining type/member equality), and importing (converting external types into dnlib references).

For detailed information about reading assemblies from disk, see [Reading Assemblies](#3). For information about the type system itself, see [Type System](#5).

## Overview

When working with .NET assemblies, you frequently encounter references to types and members defined in other assemblies. For example, a `TypeRef` might reference `System.String` from mscorlib, or a `MemberRef` might reference a method in a different assembly. The Resolution and Import System provides the infrastructure to:

1. **Locate assemblies** on disk (GAC, local directories, probing paths)
2. **Resolve references** to their actual definitions (TypeRef → TypeDef, MemberRef → MethodDef/FieldDef)
3. **Compare types and signatures** to determine equivalence across different representations
4. **Import external types** from `System.Reflection` into dnlib's metadata model

This system is critical for any tool that needs to analyze relationships between assemblies, such as decompilers, obfuscators, or static analysis tools.

Sources: [src/DotNet/AssemblyResolver.cs:1-824](), [src/DotNet/Resolver.cs:1-164](), [src/DotNet/Importer.cs:1-676](), [src/DotNet/SigComparer.cs:1-1580]()

## Core Components

The following diagram shows the primary classes in the Resolution and Import System and their relationships:

```mermaid
graph TB
    subgraph "Assembly Resolution"
        IAssemblyResolver["IAssemblyResolver<br/>(interface)"]
        AssemblyResolver["AssemblyResolver<br/>Searches GAC, disk, probing paths"]
        ModuleContext["ModuleContext<br/>Shared resolver instance"]
    end
    
    subgraph "Type and Member Resolution"
        IResolver["IResolver<br/>(interface)"]
        Resolver["Resolver<br/>Resolves TypeRef/MemberRef"]
        ITypeDefFinder["ITypeDefFinder<br/>(interface)"]
        TypeDefFinder["TypeDefFinder<br/>Finds types in module"]
    end
    
    subgraph "Signature Comparison"
        SigComparer["SigComparer<br/>Compares types and signatures"]
        TypeEqualityComparer["TypeEqualityComparer"]
        MethodEqualityComparer["MethodEqualityComparer"]
        FieldEqualityComparer["FieldEqualityComparer"]
        SigComparerOptions["SigComparerOptions<br/>(flags enum)"]
    end
    
    subgraph "Import System"
        Importer["Importer<br/>Converts System.Reflection to dnlib"]
        ImportMapper["ImportMapper<br/>Custom type mapping"]
        ImporterOptions["ImporterOptions<br/>(flags enum)"]
    end
    
    subgraph "References"
        TypeRef["TypeRef<br/>External type reference"]
        MemberRef["MemberRef<br/>Method/field reference"]
        TypeSpec["TypeSpec<br/>Generic instantiation"]
        MethodSpec["MethodSpec<br/>Generic method instantiation"]
    end
    
    subgraph "Definitions"
        TypeDef["TypeDef<br/>Type definition"]
        MethodDef["MethodDef<br/>Method definition"]
        FieldDef["FieldDef<br/>Field definition"]
        AssemblyDef["AssemblyDef<br/>Assembly"]
    end
    
    IAssemblyResolver -.implemented by.-> AssemblyResolver
    IResolver -.implemented by.-> Resolver
    ITypeDefFinder -.implemented by.-> TypeDefFinder
    
    AssemblyResolver --> ModuleContext
    Resolver --> AssemblyResolver
    Resolver --> TypeDefFinder
    
    TypeEqualityComparer --> SigComparer
    MethodEqualityComparer --> SigComparer
    FieldEqualityComparer --> SigComparer
    SigComparer --> SigComparerOptions
    
    Importer --> ImportMapper
    Importer --> ImporterOptions
    Importer --> Resolver
    
    TypeRef -.resolves to.-> TypeDef
    MemberRef -.resolves to.-> MethodDef
    MemberRef -.resolves to.-> FieldDef
    TypeSpec -.resolves to.-> TypeDef
    MethodSpec -.uses.-> MethodDef
    
    Resolver -.produces.-> TypeDef
    Resolver -.produces.-> MethodDef
    Resolver -.produces.-> FieldDef
    AssemblyResolver -.produces.-> AssemblyDef
    Importer -.creates.-> TypeRef
    Importer -.creates.-> MemberRef
```

Sources: [src/DotNet/IAssemblyResolver.cs:9-18](), [src/DotNet/IResolver.cs:7-34](), [src/DotNet/AssemblyResolver.cs:14-822](), [src/DotNet/Resolver.cs:10-163](), [src/DotNet/SigComparer.cs:8-519](), [src/DotNet/Importer.cs:51-167]()

## Resolution Flow

The resolution process follows a multi-stage pipeline to locate definitions from references:

```mermaid
flowchart TD
    Start["Client Code<br/>Has TypeRef or MemberRef"]
    
    Start --> CheckCache{"Check Module's<br/>AssemblyResolver Cache"}
    CheckCache -->|Hit| ReturnCached["Return Cached<br/>AssemblyDef"]
    CheckCache -->|Miss| SearchPaths
    
    SearchPaths["Search Paths<br/>(ordered)"]
    SearchPaths --> PreSearch["1. PreSearchPaths<br/>(custom paths)"]
    PreSearch --> SearchGAC["2. GAC Search<br/>(if enabled)"]
    SearchGAC --> ModulePaths["3. Module Directory<br/>+ probing paths"]
    ModulePaths --> PostSearch["4. PostSearchPaths<br/>(custom paths)"]
    
    PostSearch --> LoadAsm{"Assembly<br/>Found?"}
    LoadAsm -->|Yes| FindExact{"FindExactMatch<br/>enabled?"}
    LoadAsm -->|No| ReturnNull["Return null"]
    
    FindExact -->|Yes| ExactCompare["Compare Assembly Name<br/>Exactly"]
    FindExact -->|No| ClosestCompare["Find Closest<br/>Version Match"]
    
    ExactCompare --> MatchResult{"Matches?"}
    MatchResult -->|Yes| CacheAdd["Add to Cache"]
    MatchResult -->|No| ReturnNull
    
    ClosestCompare --> CacheAdd
    CacheAdd --> EnableTypeDefCache{"EnableTypeDefCache<br/>enabled?"}
    EnableTypeDefCache -->|Yes| EnableCache["Enable type cache<br/>on all modules"]
    EnableTypeDefCache -->|No| ResolveType
    EnableCache --> ResolveType
    
    ResolveType["Resolve TypeRef<br/>within Assembly"]
    ResolveType --> CheckTypeDef{"Found in<br/>TypeDef table?"}
    CheckTypeDef -->|Yes| ReturnTypeDef["Return TypeDef"]
    CheckTypeDef -->|No| CheckExported["Check ExportedType<br/>table"]
    
    CheckExported --> ForwardChain{"Type<br/>Forwarded?"}
    ForwardChain -->|Yes| SearchPaths
    ForwardChain -->|No| ReturnNull
    
    ReturnCached --> End["Return Result"]
    ReturnTypeDef --> End
    ReturnNull --> End
```

Sources: [src/DotNet/AssemblyResolver.cs:213-283](), [src/DotNet/AssemblyResolver.cs:393-415](), [src/DotNet/Resolver.cs:32-74](), [src/DotNet/Resolver.cs:76-95]()

## Assembly Resolution Details

`AssemblyResolver` is the primary class responsible for locating assemblies. It searches multiple locations in priority order:

| Search Location | Description | Configuration |
|----------------|-------------|---------------|
| **PreSearchPaths** | Custom paths searched first | `AssemblyResolver.PreSearchPaths` list |
| **GAC** | Global Assembly Cache (Windows) or Mono GAC | `AssemblyResolver.UseGAC` property |
| **Module Directory** | Same directory as the source module | Automatic |
| **Probing Paths** | Paths from .config file `<probing>` element | Parsed from assembly.dll.config |
| **PostSearchPaths** | Custom paths searched last | `AssemblyResolver.PostSearchPaths` list |

The resolver maintains an internal cache (`Dictionary<string, AssemblyDef>`) keyed by assembly full name to avoid redundant disk I/O:

```mermaid
graph LR
    Resolve["Resolve(IAssembly, ModuleDef)"]
    Resolve --> CheckCache{"Cache<br/>Contains Key?"}
    CheckCache -->|Yes| ReturnCached["Return Cached"]
    CheckCache -->|No| FrameworkRedirect["Apply Framework<br/>Redirect (optional)"]
    FrameworkRedirect --> Search["Search Paths"]
    Search --> Load["ModuleDefMD.Load(path)"]
    Load --> Compare["Compare Assembly Names"]
    Compare --> AddCache["Add to Cache"]
    AddCache --> Return["Return AssemblyDef"]
```

**Key Properties:**

- `FindExactMatch` (bool): If true, assembly version/token must match exactly. If false, finds closest version match.
- `EnableFrameworkRedirect` (bool): Redirects .NET Framework assemblies to match source module's framework version.
- `EnableTypeDefCache` (bool): Enables O(1) type lookup in resolved assemblies by building a hash table.
- `UseGAC` (bool): Whether to search the Global Assembly Cache.

Sources: [src/DotNet/AssemblyResolver.cs:139-210](), [src/DotNet/AssemblyResolver.cs:393-447](), [src/DotNet/AssemblyResolver.cs:467-495](), [src/DotNet/AssemblyResolver.cs:583-687]()

## Type and Member Resolution

The `Resolver` class resolves `TypeRef` and `MemberRef` instances to their actual definitions:

```mermaid
graph TB
    TypeRefResolve["TypeRef.Resolve()"]
    MemberRefResolve["MemberRef.Resolve()"]
    
    TypeRefResolve --> GetScope["Get ResolutionScope"]
    GetScope --> ScopeType{"Scope Type?"}
    
    ScopeType -->|AssemblyRef| ResolveAsm["Resolve Assembly<br/>(via IAssemblyResolver)"]
    ScopeType -->|ModuleDef| SearchModule["Search Module.Types"]
    ScopeType -->|ModuleRef| FindModule["Find Module in Assembly"]
    ScopeType -->|null| SearchCurrent["Search Current Module"]
    
    ResolveAsm --> FindType["Assembly.Find(TypeRef)"]
    FindType --> TypeDefFound{"TypeDef<br/>Found?"}
    TypeDefFound -->|Yes| ReturnTypeDef["Return TypeDef"]
    TypeDefFound -->|No| CheckExported["Check ExportedType<br/>Follow forwarding chain"]
    
    CheckExported --> ResolveAsm
    
    SearchModule --> TypeDefFound
    FindModule --> TypeDefFound
    SearchCurrent --> TypeDefFound
    
    MemberRefResolve --> GetParent["Get Parent<br/>(IMemberRefParent)"]
    GetParent --> ParentType{"Parent Type?"}
    
    ParentType -->|TypeRef| ResolveParent["Resolve TypeRef to TypeDef"]
    ParentType -->|TypeDef| UseDirect["Use TypeDef directly"]
    ParentType -->|TypeSpec| ExtractGeneric["Extract underlying type"]
    ParentType -->|ModuleRef| GetGlobalType["Get Module's GlobalType"]
    
    ResolveParent --> FindMember["TypeDef.Resolve(MemberRef)"]
    UseDirect --> FindMember
    ExtractGeneric --> ResolveParent
    GetGlobalType --> FindMember
    
    FindMember --> MemberFound{"Member<br/>Found?"}
    MemberFound -->|Yes| ReturnMember["Return MethodDef<br/>or FieldDef"]
    MemberFound -->|No| ReturnNull["Return null"]
```

The `Resolver` class uses `SigComparer` internally to match references with definitions, since names alone are insufficient (e.g., overloaded methods require signature comparison).

Sources: [src/DotNet/Resolver.cs:32-74](), [src/DotNet/Resolver.cs:115-161](), [src/DotNet/Resolver.cs:76-112]()

## Signature Comparison System

`SigComparer` provides semantic equality testing for types, methods, fields, properties, and events. This is necessary because the same logical type can have multiple representations:

| Representation | Example | Usage Context |
|---------------|---------|---------------|
| `TypeDef` | Actual definition in module | When type is defined locally |
| `TypeRef` | Reference to external type | When type is from another assembly |
| `TypeSpec` | Generic instantiation like `List<int>` | When type has generic arguments |
| `TypeSig` | Type signature (in-memory) | When describing types in signatures |
| `ExportedType` | Type forwarded to another assembly | When type moved between assemblies |

The comparison must handle all combinations (TypeDef vs TypeRef, TypeRef vs TypeSpec, etc.) and determine semantic equality:

```mermaid
graph TB
    Compare["SigComparer.Equals(IType a, IType b)"]
    
    Compare --> CheckRef{"Same<br/>Reference?"}
    CheckRef -->|Yes| ReturnTrue["Return true"]
    CheckRef -->|No| GetKind["Determine Type Kinds"]
    
    GetKind --> BothSame{"Both Same<br/>Kind?"}
    BothSame -->|TypeDef vs TypeDef| CompareTypeDef["Compare Module + Name<br/>+ Namespace + Nesting"]
    BothSame -->|TypeRef vs TypeRef| CompareTypeRef["Compare Scope + Name<br/>+ Namespace + Nesting"]
    BothSame -->|TypeSpec vs TypeSpec| CompareSig["Compare TypeSig"]
    BothSame -->|TypeSig vs TypeSig| CompareSig
    
    BothSame -->|No| CrossKind["Cross-Kind Comparison"]
    CrossKind --> ResolveFirst["Resolve references<br/>if needed"]
    ResolveFirst --> CompareResolved["Compare resolved<br/>definitions"]
    
    CompareTypeDef --> CheckOptions["Apply SigComparerOptions"]
    CompareTypeRef --> CheckOptions
    CompareSig --> RecurseGeneric{"Contains<br/>Generic Args?"}
    
    CheckOptions --> CaseInsensitive{"CaseInsensitive<br/>flag set?"}
    CaseInsensitive -->|Yes| IgnoreCase["Case-insensitive<br/>string comparison"]
    CaseInsensitive -->|No| CaseSensitive["Case-sensitive<br/>string comparison"]
    
    RecurseGeneric -->|Yes| CompareArgs["Recursively compare<br/>generic arguments"]
    RecurseGeneric -->|No| CompareName["Compare element type"]
    
    CompareArgs --> AllMatch{"All Args<br/>Match?"}
    AllMatch -->|Yes| ReturnTrue
    AllMatch -->|No| ReturnFalse["Return false"]
    
    IgnoreCase --> Scope{"DontCompareTypeScope<br/>flag set?"}
    CaseSensitive --> Scope
    Scope -->|Yes| SkipScope["Skip scope comparison"]
    Scope -->|No| CompareScope["Compare module/assembly"]
    
    SkipScope --> ReturnTrue
    CompareScope --> Match{"All Parts<br/>Match?"}
    Match -->|Yes| ReturnTrue
    Match -->|No| ReturnFalse
    CompareName --> Match
```

**SigComparerOptions Flags** (key options):

| Flag | Effect |
|------|--------|
| `DontCompareTypeScope` | Ignores assembly/module when comparing types |
| `CompareMethodFieldDeclaringType` | Includes declaring type in method/field comparison |
| `CaseInsensitiveAll` | Case-insensitive name matching |
| `DontCompareReturnType` | Ignores return type in method comparison |
| `PrivateScopeIsComparable` | Allows PrivateScope members to match MemberRefs |
| `ReferenceCompareForMemberDefsInSameModule` | Uses reference equality for same-module members |

Sources: [src/DotNet/SigComparer.cs:358-519](), [src/DotNet/SigComparer.cs:906-1032](), [src/DotNet/SigComparer.cs:1124-1325](), [src/DotNet/SigComparer.cs:11-353]()

## Import System

The `Importer` converts `System.Reflection` types into dnlib's metadata model. This is essential when you need to reference .NET Framework types from code that uses System.Reflection (e.g., when generating IL that calls into the BCL):

```mermaid
graph TB
    ReflectionType["System.Type<br/>(System.Reflection)"]
    ReflectionMethod["MethodInfo<br/>(System.Reflection)"]
    ReflectionField["FieldInfo<br/>(System.Reflection)"]
    
    ImportType["Importer.Import(Type)"]
    ImportMethod["Importer.Import(MethodBase)"]
    ImportField["Importer.Import(FieldInfo)"]
    
    ReflectionType --> ImportType
    ReflectionMethod --> ImportMethod
    ReflectionField --> ImportField
    
    ImportType --> CheckMapper{"ImportMapper<br/>override?"}
    CheckMapper -->|Yes| UseMapper["Use custom mapping"]
    CheckMapper -->|No| CheckCorlib{"Is CorLib<br/>primitive?"}
    
    UseMapper --> CreateRef
    CheckCorlib -->|Yes| UseCorlib["Use module.CorLibTypes"]
    CheckCorlib -->|No| CheckElementType["Determine ElementType"]
    
    CheckElementType --> ElementKind{"Element<br/>Kind?"}
    ElementKind -->|Ptr/ByRef/Array| RecurseElement["Recursively import<br/>element type"]
    ElementKind -->|GenericInst| ImportGeneric["Import generic type def<br/>+ all generic arguments"]
    ElementKind -->|Var/MVar| CreateGenericParam["Create GenericVar or<br/>GenericMVar"]
    ElementKind -->|Class/ValueType| CreateTypeRef["Create TypeRef"]
    
    RecurseElement --> WrapSig["Wrap in PtrSig/<br/>ByRefSig/ArraySig"]
    ImportGeneric --> CreateGenericInstSig["Create GenericInstSig"]
    CreateGenericParam --> ReturnSig["Return TypeSig"]
    
    CreateTypeRef --> CheckModule{"In Same<br/>Module?"}
    CheckModule -->|Yes TryToUseDefs| ResolveDef["Resolve to TypeDef"]
    CheckModule -->|No| CreateResScope["Create AssemblyRef<br/>or ModuleRef"]
    
    ResolveDef --> UseDef["Return TypeDef"]
    CreateResScope --> CreateRef["Create TypeRef"]
    CreateRef --> TryResolve{"TryToUseDefs<br/>enabled?"}
    TryResolve -->|Yes| AttemptResolve["Attempt resolve<br/>to TypeDef"]
    TryResolve -->|No| ReturnRef["Return TypeRef"]
    AttemptResolve --> Found{"Resolved?"}
    Found -->|Yes| UseDef
    Found -->|No| ReturnRef
    
    UseCorlib --> ReturnSig
    WrapSig --> ReturnSig
    CreateGenericInstSig --> ReturnSig
    UseDef --> ReturnSig
    ReturnRef --> ReturnSig
    
    ImportMethod --> MethodKind{"Generic<br/>Method?"}
    MethodKind -->|Yes| CreateMethodSpec["Create MethodSpec<br/>+ GenericInstMethodSig"]
    MethodKind -->|No| CreateMemberRef["Create MemberRef<br/>with MethodSig"]
    
    ImportField --> CreateFieldRef["Create MemberRef<br/>with FieldSig"]
    
    CreateMethodSpec --> ReturnMethod["Return IMethod"]
    CreateMemberRef --> ReturnMethod
    CreateFieldRef --> ReturnField["Return IField"]
```

**ImporterOptions Flags:**

| Flag | Effect |
|------|--------|
| `TryToUseTypeDefs` | Returns `TypeDef` instead of `TypeRef` when type is in target module |
| `TryToUseMethodDefs` | Returns `MethodDef` instead of `MemberRef` when method is in target module |
| `TryToUseFieldDefs` | Returns `FieldDef` instead of `MemberRef` when field is in target module |
| `TryToUseDefs` | Combines all three above flags |
| `TryToUseExistingAssemblyRefs` | Reuses existing `AssemblyRef` instances when possible |

**ImportMapper** allows custom type mapping when entities have been renamed in the target module.

Sources: [src/DotNet/Importer.cs:169-262](), [src/DotNet/Importer.cs:446-532](), [src/DotNet/Importer.cs:612-669](), [src/DotNet/Importer.cs:54-90](), [src/DotNet/Importer.cs:12-49]()

## Common Usage Patterns

### Pattern 1: Basic Assembly Resolution

```csharp
// Create resolver with default context
var resolver = new AssemblyResolver();
resolver.DefaultModuleContext = new ModuleContext(resolver);

// Add custom search paths
resolver.PreSearchPaths.Add(@"C:\MyLibs");

// Resolve an assembly
var asmRef = module.GetAssemblyRef("System.Core");
var asmDef = resolver.Resolve(asmRef, module);

if (asmDef != null) {
    // Found assembly
    var types = asmDef.ManifestModule.Types;
}
```

### Pattern 2: Resolving TypeRef to TypeDef

```csharp
// Get or create a Resolver
var resolver = new Resolver(assemblyResolver);

// Resolve a TypeRef
TypeRef typeRef = /* ... */;
TypeDef typeDef = resolver.Resolve(typeRef, sourceModule);

if (typeDef != null) {
    // Successfully resolved
    var methods = typeDef.Methods;
}
```

### Pattern 3: Importing System.Reflection Types

```csharp
var module = ModuleDefMD.Load("MyAssembly.dll");
var importer = new Importer(module);

// Import a type
var stringType = importer.Import(typeof(string));
// Returns: TypeRef to System.String in mscorlib

// Import a method
var concatMethod = typeof(string).GetMethod("Concat", 
    new[] { typeof(string), typeof(string) });
var methodRef = importer.Import(concatMethod);
// Returns: MemberRef to String.Concat(string, string)
```

### Pattern 4: Comparing Types Across Assemblies

```csharp
var comparer = new SigComparer(SigComparerOptions.DontCompareTypeScope);

TypeRef typeRef1 = /* from module1 */;
TypeDef typeDef2 = /* from module2 */;

if (comparer.Equals(typeRef1, typeDef2)) {
    // Same logical type despite different representations
}

// Use predefined comparers
var typeEqComp = TypeEqualityComparer.Instance;
var methodEqComp = MethodEqualityComparer.DontCompareDeclaringTypes;
```

### Pattern 5: Using ModuleContext

```csharp
// ModuleContext ties resolver to modules
var resolver = new AssemblyResolver();
var moduleCtx = new ModuleContext(resolver);

// Load module with context
var module = ModuleDefMD.Load("Library.dll", moduleCtx);

// Resolver is automatically used for TypeRef.Resolve()
var typeRef = module.GetTypeRef("System", "Object");
var typeDef = typeRef.Resolve(); // Uses moduleCtx.AssemblyResolver
```

Sources: [src/DotNet/AssemblyResolver.cs:199-210](), [src/DotNet/Resolver.cs:28-29](), [src/DotNet/Resolver.cs:32-74](), [src/DotNet/Importer.cs:118-167](), [src/DotNet/SigComparer.cs:524-589]()

## Caching and Performance

The Resolution and Import System uses several caching strategies to optimize performance:

| Cache Type | Location | Key | Purpose |
|-----------|----------|-----|---------|
| **Assembly Cache** | `AssemblyResolver.cachedAssemblies` | Assembly full name | Avoid re-loading assemblies from disk |
| **Module Search Paths** | `AssemblyResolver.moduleSearchPaths` | ModuleDef | Cache probing paths per module |
| **TypeDef Cache** | `ModuleDef.EnableTypeDefFindCache` | Type full name or TypeRef | O(1) type lookup instead of O(n) linear search |
| **Comparison Cache** | `RecursionCounter` in SigComparer | N/A | Prevent infinite recursion on circular type references |

**Performance Tips:**

1. Enable `AssemblyResolver.EnableTypeDefCache = true` (default) for resolved assemblies
2. Add frequently-searched directories to `PreSearchPaths` to avoid GAC searches
3. Set `FindExactMatch = false` to allow version-flexible resolution
4. Use `ITypeDefFinder.IsCacheEnabled = true` for O(1) type lookups in large modules
5. Reuse `SigComparer` and equality comparer instances instead of creating new ones

Sources: [src/DotNet/AssemblyResolver.cs:32-41](), [src/DotNet/AssemblyResolver.cs:252-261](), [src/DotNet/AssemblyResolver.cs:168-176](), [src/DotNet/TypeDefFinder.cs:29-71](), [src/DotNet/SigComparer.cs:540-542]()

## Error Handling

Resolution operations may fail for various reasons. The system provides both nullable and exception-throwing variants:

| Method Pattern | Behavior on Failure | Example |
|---------------|---------------------|---------|
| `Resolve(...)` | Returns `null` | `TypeDef td = typeRef.Resolve();` |
| `ResolveThrow(...)` | Throws exception | `TypeDef td = typeRef.ResolveThrow();` |

**Exception Types:**

- `AssemblyResolveException`: Assembly could not be located
- `TypeResolveException`: Type could not be resolved
- `MemberRefResolveException`: Method or field could not be resolved

Example error handling:

```csharp
try {
    var typeDef = resolver.ResolveThrow(typeRef, sourceModule);
    // Use typeDef
} catch (TypeResolveException ex) {
    // Handle resolution failure
    Console.WriteLine($"Failed to resolve: {ex.Message}");
}

// Or use null-checking pattern
var typeDef = resolver.Resolve(typeRef, sourceModule);
if (typeDef == null) {
    // Handle resolution failure
}
```

Sources: [src/DotNet/IAssemblyResolver.cs:56-64](), [src/DotNet/IResolver.cs:62-67](), [src/DotNet/IResolver.cs:76-81]()

## Related Pages

For more detailed information about specific subsystems:

- **[Assembly Resolution](#6.1)**: Detailed coverage of `AssemblyResolver`, GAC searching, probing paths, and framework redirection
- **[Type and Member Resolution](#6.2)**: In-depth explanation of `Resolver`, `TypeRef.Resolve()`, `MemberRef.Resolve()`, and `ExportedType` forwarding
- **[Signature Comparison (SigComparer)](#6.3)**: Complete guide to `SigComparer`, equality comparers, options flags, and hash code generation
- **[Importing Types (Importer)](#6.4)**: Detailed documentation on `Importer`, `ImportMapper`, converting System.Reflection types, and generic method handling

---

# Page: Assembly Resolution

# Assembly Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/AssemblyResolver.cs](src/DotNet/AssemblyResolver.cs)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/IAssemblyResolver.cs](src/DotNet/IAssemblyResolver.cs)
- [src/DotNet/IResolver.cs](src/DotNet/IResolver.cs)
- [src/DotNet/ITypeDefFinder.cs](src/DotNet/ITypeDefFinder.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/NullResolver.cs](src/DotNet/NullResolver.cs)
- [src/DotNet/Resolver.cs](src/DotNet/Resolver.cs)
- [src/DotNet/TypeDefFinder.cs](src/DotNet/TypeDefFinder.cs)
- [src/DotNet/Writer/DataWriter.cs](src/DotNet/Writer/DataWriter.cs)

</details>



## Purpose and Scope

Assembly resolution is the process of locating and loading referenced .NET assemblies when reading or manipulating PE files. The `AssemblyResolver` class searches for assemblies across the Global Assembly Cache (GAC), local file system, and custom search paths to resolve `AssemblyRef` references to `AssemblyDef` instances.

This page covers the `AssemblyResolver` class, `ModuleContext`, search paths, GAC lookup, and assembly caching. For resolving specific types and members within assemblies, see [Type and Member Resolution](#6.2). For importing types from external sources, see [Importing Types](#6.4).

---

## Core Architecture

### IAssemblyResolver Interface

The `IAssemblyResolver` interface defines the contract for assembly resolution:

```mermaid
classDiagram
    class IAssemblyResolver {
        <<interface>>
        +Resolve(IAssembly assembly, ModuleDef sourceModule) AssemblyDef
    }
    
    class AssemblyResolver {
        +DefaultModuleContext ModuleContext
        +FindExactMatch bool
        +EnableFrameworkRedirect bool
        +EnableTypeDefCache bool
        +UseGAC bool
        +PreSearchPaths IList~string~
        +PostSearchPaths IList~string~
        +Resolve(IAssembly assembly, ModuleDef sourceModule) AssemblyDef
        +AddToCache(AssemblyDef asm) bool
        +Remove(AssemblyDef asm) bool
        +Clear() void
        #PreFindAssemblies() IEnumerable~string~
        #FindAssemblies() IEnumerable~string~
        #PostFindAssemblies() IEnumerable~string~
    }
    
    class NullResolver {
        +Instance NullResolver
        +Resolve(...) AssemblyDef
    }
    
    class ModuleContext {
        +AssemblyResolver IAssemblyResolver
        +Resolver IResolver
    }
    
    IAssemblyResolver <|.. AssemblyResolver
    IAssemblyResolver <|.. NullResolver
    ModuleContext --> IAssemblyResolver
    AssemblyResolver --> ModuleContext : DefaultModuleContext
```

**Sources:** [src/DotNet/IAssemblyResolver.cs:1-101](), [src/DotNet/AssemblyResolver.cs:1-823](), [src/DotNet/NullResolver.cs:1-26]()

### ModuleContext

`ModuleContext` serves as a shared context containing the assembly resolver and type resolver. When loading modules, the same `ModuleContext` should be shared across all modules to enable proper cross-assembly resolution:

```csharp
// Create shared context
ModuleContext modCtx = ModuleDef.CreateModuleContext();
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;

// Configure resolver
asmResolver.EnableTypeDefCache = true;
asmResolver.UseGAC = true;

// Load module with shared context
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\file.exe", modCtx);

// Add manually loaded assemblies to cache
asmResolver.AddToCache(module);
```

**Sources:** [README.md:404-424](), [src/DotNet/ModuleCreationOptions.cs:1-96]()

---

## Assembly Search Strategy

### Search Order and Flow

The `AssemblyResolver` searches for assemblies in a specific order, attempting to find either an exact match or the closest version match:

```mermaid
flowchart TD
    Start["Resolve(IAssembly assembly, ModuleDef sourceModule)"] --> Cache{"Check cachedAssemblies"}
    Cache -->|Found| ReturnCached["Return cached AssemblyDef"]
    Cache -->|Not Found| Framework["Apply FrameworkRedirect if enabled"]
    
    Framework --> PreSearch["PreFindAssemblies()"]
    PreSearch --> PreExact{"FindExactAssembly() in PreSearchPaths"}
    PreExact -->|Found| CacheNew["Add to cache and return"]
    PreExact -->|Not Found| MainSearch["FindAssemblies()"]
    
    MainSearch --> WinRT{"IsContentTypeWindowsRuntime?"}
    WinRT -->|Yes| WinMD["Search SystemRoot\\WinMetadata"]
    WinRT -->|No| GAC["Search GAC (if UseGAC=true)"]
    
    GAC --> ModSearch["Search Module-specific paths"]
    WinMD --> ModSearch
    
    ModSearch --> MainExact{"FindExactAssembly() found?"}
    MainExact -->|Found| CacheNew
    MainExact -->|Not Found| PostSearch["PostFindAssemblies()"]
    
    PostSearch --> PostExact{"FindExactAssembly() in PostSearchPaths"}
    PostExact -->|Found| CacheNew
    PostExact -->|Not Found| ExactCheck{"FindExactMatch mode?"}
    
    ExactCheck -->|Yes| CacheNull["Cache null entry and return null"]
    ExactCheck -->|No| Fuzzy["FindClosestAssembly() across all paths"]
    Fuzzy --> FuzzyFound{"Closest version found?"}
    FuzzyFound -->|Yes| CacheNew
    FuzzyFound -->|No| CacheNull
```

**Sources:** [src/DotNet/AssemblyResolver.cs:213-283](), [src/DotNet/AssemblyResolver.cs:393-415]()

### Search Path Categories

The resolver uses three categories of search paths:

| Category | Property | Description | Priority |
|----------|----------|-------------|----------|
| Pre-Search | `PreSearchPaths` | Paths searched before standard locations | Highest |
| Standard | N/A | GAC, module directory, .config private paths | Medium |
| Post-Search | `PostSearchPaths` | Paths searched after standard locations | Lowest |

```mermaid
graph LR
    subgraph "Search Path Resolution"
        Pre["PreSearchPaths<br/>(User-defined)"]
        Standard["Standard Paths"]
        Post["PostSearchPaths<br/>(User-defined)"]
        
        Pre --> Standard
        Standard --> Post
    end
    
    subgraph "Standard Paths Detail"
        GAC["GAC Search<br/>(Windows/Mono)"]
        ModDir["Module Directory"]
        Config["Private Paths<br/>(from .config file)"]
        WinMD["WinMetadata<br/>(for WinRT types)"]
        
        GAC --> ModDir
        ModDir --> Config
        WinMD -.alternative.-> ModDir
    end
    
    Standard --> GAC
```

**Sources:** [src/DotNet/AssemblyResolver.cs:536-551](), [src/DotNet/AssemblyResolver.cs:560-581]()

### GAC Resolution

The Global Assembly Cache (GAC) stores shared assemblies. The resolver supports both Windows GAC and Mono GAC structures:

#### Windows GAC Structure

```
C:\Windows\assembly\               (.NET 1.x/2.x)
├── GAC_32\
├── GAC_64\
├── GAC_MSIL\
└── GAC\

C:\Windows\Microsoft.NET\assembly\ (.NET 4.x)
├── GAC_32\
├── GAC_64\
└── GAC_MSIL\
```

#### Mono GAC Structure

```
/usr/lib/mono/gac/
└── AssemblyName\
    └── Version_Culture_PublicKeyToken\
        └── AssemblyName.dll
```

**GAC Version Priority:**

The resolver attempts to match the GAC version to the source module's CLR version:

```csharp
// Determines GAC search order based on source module
int version = sourceModule is null ? int.MinValue : 
              sourceModule.IsClr40 ? 4 : 2;

// Searches GAC v4 first for .NET 4.x modules, then falls back to GAC v2
// Searches GAC v2 first for .NET 2.x modules, then falls back to GAC v4
```

**Sources:** [src/DotNet/AssemblyResolver.cs:57-117](), [src/DotNet/AssemblyResolver.cs:589-600](), [src/DotNet/AssemblyResolver.cs:602-654]()

### Module-Specific Search Paths

The resolver automatically discovers additional search paths for each module by parsing its `.config` file:

```xml
<!-- MyApp.exe.config -->
<configuration>
  <runtime>
    <assemblyBinding xmlns="urn:schemas-microsoft-com:asm.v1">
      <probing privatePath="bin;lib\assemblies" />
    </assemblyBinding>
  </runtime>
</configuration>
```

This configuration adds the following paths to the search:
- `<ModuleDirectory>\bin`
- `<ModuleDirectory>\lib\assemblies`

```mermaid
graph TD
    Module["Module at C:\\App\\MyApp.exe"] --> Config["Check for MyApp.exe.config"]
    Config -->|Exists| Parse["Parse XML for &lt;probing&gt; element"]
    Parse --> Extract["Extract privatePath attribute"]
    Extract --> Split["Split by semicolon"]
    Split --> Paths["Add relative paths to search list"]
    
    Paths --> P1["C:\\App\\bin"]
    Paths --> P2["C:\\App\\lib\\assemblies"]
    
    Config -->|Not Found| Default["Use module directory only"]
    Default --> D1["C:\\App"]
```

**Sources:** [src/DotNet/AssemblyResolver.cs:741-783](), [src/DotNet/AssemblyResolver.cs:785-821]()

---

## Resolution Modes

### Exact Match vs Closest Match

The `FindExactMatch` property controls the resolution behavior:

| Mode | Property Value | Behavior |
|------|---------------|----------|
| **Exact Match** | `FindExactMatch = true` | Returns only assemblies with exact version, culture, and public key token match. Returns `null` if no exact match exists. |
| **Closest Match** | `FindExactMatch = false` (default) | First attempts exact match. If that fails, finds the assembly with the closest version number using `AssemblyNameComparer.CompareClosest()`. |

```mermaid
flowchart TD
    Start["Resolve Request:<br/>MyLib, Version=2.0.0.0"] --> Exact{"FindExactMatch?"}
    
    Exact -->|true| Search1["Search for Version 2.0.0.0"]
    Search1 --> Found1{"Found?"}
    Found1 -->|Yes| Return1["Return MyLib 2.0.0.0"]
    Found1 -->|No| Null["Return null"]
    
    Exact -->|false| Search2["Search for Version 2.0.0.0"]
    Search2 --> Found2{"Found?"}
    Found2 -->|Yes| Return2["Return MyLib 2.0.0.0"]
    Found2 -->|No| Fuzzy["FindClosestAssembly()"]
    
    Fuzzy --> Available["Available assemblies:<br/>- MyLib 1.5.0.0<br/>- MyLib 2.1.0.0<br/>- MyLib 3.0.0.0"]
    Available --> Compare["Use AssemblyNameComparer"]
    Compare --> Select["Select MyLib 2.1.0.0<br/>(closest version >= requested)"]
    Select --> Return3["Return MyLib 2.1.0.0"]
```

**Sources:** [src/DotNet/AssemblyResolver.cs:147-155](), [src/DotNet/AssemblyResolver.cs:407-412](), [src/DotNet/AssemblyResolver.cs:449-495]()

### Framework Redirection

`EnableFrameworkRedirect` automatically redirects .NET Framework assembly references to match the source module's framework version. This is useful when code compiled for .NET 3.5 references an assembly that should resolve to its .NET 4.0 equivalent:

```csharp
// Example: Resolving System.Core
// Source module: .NET 4.0 assembly
// Reference: System.Core, Version=3.5.0.0

// With EnableFrameworkRedirect = true:
// The resolver redirects the request to System.Core, Version=4.0.0.0
// before searching, ensuring version compatibility.
```

This redirection is handled by the `FrameworkRedirect` class before the search begins:

```csharp
if (EnableFrameworkRedirect && !FindExactMatch)
    FrameworkRedirect.ApplyFrameworkRedirect(ref assembly, sourceModule);
```

**Sources:** [src/DotNet/AssemblyResolver.cs:157-166](), [src/DotNet/AssemblyResolver.cs:217-218]()

---

## Caching and Performance

### Assembly Cache

The `AssemblyResolver` maintains an internal cache (`cachedAssemblies`) mapping assembly full names to `AssemblyDef` instances. This prevents redundant disk I/O and module parsing:

```mermaid
graph TD
    Resolve["Resolve(IAssembly)"] --> Key["Generate cache key:<br/>FullNameToken"]
    Key --> Check{"Key in cachedAssemblies?"}
    Check -->|Yes| Return["Return cached AssemblyDef"]
    Check -->|No| Search["Perform file system search"]
    Search --> Load["ModuleDefMD.Load(path)"]
    Load --> Cache["Add to cachedAssemblies"]
    Cache --> Return
```

**Cache Key Generation:**

```csharp
// Uses FullNameToken to ensure PublicKeyToken is used (not PublicKey)
string key = assembly.FullNameToken;

// Example: "System.Core, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
```

**Sources:** [src/DotNet/AssemblyResolver.cs:32-33](), [src/DotNet/AssemblyResolver.cs:388-391](), [src/DotNet/AssemblyResolver.cs:241-279]()

### EnableTypeDefCache

The `EnableTypeDefCache` property controls whether resolved assemblies have their `TypeDef` cache enabled:

```csharp
if (enableTypeDefCache) {
    var modules = resolvedAssembly.Modules;
    int count = modules.Count;
    for (int i = 0; i < count; i++) {
        var module = modules[i];
        if (module is not null)
            module.EnableTypeDefFindCache = true;
    }
}
```

When enabled, type lookups in resolved assemblies become O(1) instead of O(n). This should only be enabled for read-only assemblies:

| Scenario | Recommended Value |
|----------|-------------------|
| Reading assemblies for analysis | `true` |
| Modifying assemblies | `false` |
| Build-time resolution | `true` |

**Sources:** [src/DotNet/AssemblyResolver.cs:168-176](), [src/DotNet/AssemblyResolver.cs:252-260](), [README.md:411-414]()

### Manual Cache Management

The `AssemblyResolver` provides methods for explicit cache management:

```csharp
// Add assembly to cache
bool added = asmResolver.AddToCache(module);

// Remove assembly from cache
bool removed = asmResolver.Remove(module.Assembly);

// Clear entire cache (disposes all cached modules)
asmResolver.Clear();

// Get all cached assemblies
IEnumerable<AssemblyDef> cached = asmResolver.GetCachedAssemblies();
```

**Important:** `Clear()` disposes all cached modules. Remove your own assemblies using `Remove()` before calling `Clear()` if you don't want them disposed.

**Sources:** [src/DotNet/AssemblyResolver.cs:285-315](), [src/DotNet/AssemblyResolver.cs:317-345](), [src/DotNet/AssemblyResolver.cs:347-370](), [src/DotNet/AssemblyResolver.cs:372-386](), [README.md:417-424]()

---

## Configuration and Customization

### AssemblyResolver Properties

The following table summarizes key configuration properties:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `DefaultModuleContext` | `ModuleContext` | `null` | Module context used when `sourceModule` context is null |
| `FindExactMatch` | `bool` | `false` | If `true`, only exact version matches are returned |
| `EnableFrameworkRedirect` | `bool` | `true` | If `true`, applies .NET Framework version redirection |
| `EnableTypeDefCache` | `bool` | `true` | If `true`, enables type cache in resolved assemblies |
| `UseGAC` | `bool` | `true` | If `true`, searches the Global Assembly Cache |
| `PreSearchPaths` | `IList<string>` | Empty | Paths searched before standard locations |
| `PostSearchPaths` | `IList<string>` | Empty | Paths searched after standard locations |

**Sources:** [src/DotNet/AssemblyResolver.cs:30-41](), [src/DotNet/AssemblyResolver.cs:139-194]()

### Custom Search Path Configuration

```csharp
var asmResolver = new AssemblyResolver();

// Add pre-search paths (highest priority)
asmResolver.PreSearchPaths.Add(@"C:\MyLibs");
asmResolver.PreSearchPaths.Add(@"C:\ThirdParty");

// Add post-search paths (lowest priority)
asmResolver.PostSearchPaths.Add(@"C:\Fallback");

// Disable GAC for .NET Core assemblies
asmResolver.UseGAC = false;

// Add .NET Core reference assemblies
asmResolver.PostSearchPaths.Add(@"C:\Program Files\dotnet\shared\Microsoft.NETCore.App\6.0.0");
```

**Sources:** [src/DotNet/AssemblyResolver.cs:186-194](), [README.md:20-24]()

### Extending AssemblyResolver

The `AssemblyResolver` class provides protected virtual methods for customization:

```csharp
public class CustomAssemblyResolver : AssemblyResolver {
    protected override IEnumerable<string> PreFindAssemblies(
        IAssembly assembly, 
        ModuleDef sourceModule, 
        bool matchExactly) 
    {
        // Custom pre-search logic
        yield return GetCustomPath(assembly);
        
        // Chain to base implementation
        foreach (var path in base.PreFindAssemblies(assembly, sourceModule, matchExactly))
            yield return path;
    }
    
    protected override IEnumerable<string> FindAssemblies(
        IAssembly assembly, 
        ModuleDef sourceModule, 
        bool matchExactly) 
    {
        // Custom standard search logic
        foreach (var path in base.FindAssemblies(assembly, sourceModule, matchExactly))
            yield return path;
    }
    
    protected override IEnumerable<string> PostFindAssemblies(
        IAssembly assembly, 
        ModuleDef sourceModule, 
        bool matchExactly) 
    {
        // Custom post-search logic
        foreach (var path in base.PostFindAssemblies(assembly, sourceModule, matchExactly))
            yield return path;
    }
    
    protected override IEnumerable<string> GetModuleSearchPaths(ModuleDef module) {
        // Custom module-specific paths
        foreach (var path in base.GetModuleSearchPaths(module))
            yield return path;
    }
}
```

**Sources:** [src/DotNet/AssemblyResolver.cs:529-551](), [src/DotNet/AssemblyResolver.cs:553-581](), [src/DotNet/AssemblyResolver.cs:726-748]()

---

## Common Usage Patterns

### Basic Setup

```csharp
// Create shared context with default assembly resolver
ModuleContext modCtx = ModuleDef.CreateModuleContext();
AssemblyResolver asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;

// Configure resolver
asmResolver.EnableTypeDefCache = true;

// Load module
ModuleDefMD module = ModuleDefMD.Load(@"C:\path\to\assembly.dll", modCtx);

// Add to cache so other modules can find it
asmResolver.AddToCache(module);
```

### .NET Core Assembly Resolution

```csharp
var modCtx = ModuleDef.CreateModuleContext();
var asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;

// Disable GAC (not used by .NET Core)
asmResolver.UseGAC = false;

// Add .NET Core runtime path
string runtimePath = @"C:\Program Files\dotnet\shared\Microsoft.NETCore.App\6.0.0";
asmResolver.PostSearchPaths.Add(runtimePath);

// Add reference assemblies
string refPath = @"C:\Program Files\dotnet\packs\Microsoft.NETCore.App.Ref\6.0.0\ref\net6.0";
asmResolver.PostSearchPaths.Add(refPath);

ModuleDefMD module = ModuleDefMD.Load(@"C:\MyApp.dll", modCtx);
asmResolver.AddToCache(module);
```

**Sources:** [README.md:20-24]()

### Handling Resolution Failures

```csharp
ModuleContext modCtx = ModuleDef.CreateModuleContext();
var asmResolver = (AssemblyResolver)modCtx.AssemblyResolver;

// Add custom paths
asmResolver.PreSearchPaths.Add(@"C:\CustomLibs");

ModuleDefMD module = ModuleDefMD.Load(@"C:\App.exe", modCtx);
asmResolver.AddToCache(module);

// Resolve a reference
var assemblyRef = module.GetAssemblyRefs().FirstOrDefault();
AssemblyDef resolved = asmResolver.Resolve(assemblyRef, module);

if (resolved is null) {
    Console.WriteLine($"Failed to resolve: {assemblyRef.FullName}");
    // Handle missing assembly
} else {
    Console.WriteLine($"Resolved to: {resolved.ManifestModule.Location}");
}
```

### Multi-Module Resolution

```csharp
// Create shared resolver for multiple modules
ModuleContext sharedCtx = ModuleDef.CreateModuleContext();
var resolver = (AssemblyResolver)sharedCtx.AssemblyResolver;
resolver.EnableTypeDefCache = true;

// Load and cache all modules
var modules = new List<ModuleDefMD>();
foreach (var path in Directory.GetFiles(@"C:\Assemblies", "*.dll")) {
    var mod = ModuleDefMD.Load(path, sharedCtx);
    modules.Add(mod);
    resolver.AddToCache(mod);
}

// Now all modules can resolve references to each other
foreach (var mod in modules) {
    foreach (var asmRef in mod.GetAssemblyRefs()) {
        var resolved = resolver.Resolve(asmRef, mod);
        // Process resolved assembly
    }
}
```

**Sources:** [README.md:404-424]()

### Thread Safety

When `THREAD_SAFE` is defined during compilation, the `AssemblyResolver` uses reader-writer locks to protect its internal cache. However, the default build does not define `THREAD_SAFE`. For thread-safe usage:

```csharp
// Build dnlib with THREAD_SAFE defined, or ensure single-threaded access
var resolver = new AssemblyResolver();

// Option 1: Use locks externally
lock (resolverLock) {
    var resolved = resolver.Resolve(assemblyRef, sourceModule);
}

// Option 2: Use separate resolver per thread
// Each thread gets its own resolver instance
```

**Sources:** [src/DotNet/AssemblyResolver.cs:39-41](), [src/DotNet/AssemblyResolver.cs:220-222]()

---

# Page: Type and Member Resolution

# Type and Member Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/AssemblyResolver.cs](src/DotNet/AssemblyResolver.cs)
- [src/DotNet/ExportedType.cs](src/DotNet/ExportedType.cs)
- [src/DotNet/IAssemblyResolver.cs](src/DotNet/IAssemblyResolver.cs)
- [src/DotNet/IResolver.cs](src/DotNet/IResolver.cs)
- [src/DotNet/IType.cs](src/DotNet/IType.cs)
- [src/DotNet/ITypeDefFinder.cs](src/DotNet/ITypeDefFinder.cs)
- [src/DotNet/MemberRef.cs](src/DotNet/MemberRef.cs)
- [src/DotNet/MethodSpec.cs](src/DotNet/MethodSpec.cs)
- [src/DotNet/NullResolver.cs](src/DotNet/NullResolver.cs)
- [src/DotNet/Resolver.cs](src/DotNet/Resolver.cs)
- [src/DotNet/TypeDefFinder.cs](src/DotNet/TypeDefFinder.cs)
- [src/DotNet/TypeRef.cs](src/DotNet/TypeRef.cs)
- [src/DotNet/TypeSig.cs](src/DotNet/TypeSig.cs)
- [src/DotNet/TypeSpec.cs](src/DotNet/TypeSpec.cs)
- [src/DotNet/Writer/DataWriter.cs](src/DotNet/Writer/DataWriter.cs)

</details>



This page documents the system for resolving type and member references to their definitions within dnlib. Resolution is the process of converting cross-assembly references (`TypeRef`, `MemberRef`) into their actual definition objects (`TypeDef`, `MethodDef`, `FieldDef`). This is essential for analysis tools that need to follow type hierarchies, method implementations, or field definitions across module boundaries.

**Related pages:**
- For assembly-level resolution (finding assemblies by name), see [Assembly Resolution](#6.1)
- For comparing types and signatures for equality, see [Signature Comparison (SigComparer)](#6.3)
- For importing types from `System.Reflection`, see [Importing Types (Importer)](#6.4)

---

## Resolution Architecture

The resolution system is built around the `Resolver` class, which coordinates with the assembly resolver to locate types and members across assembly boundaries.

### Core Resolution Interfaces

| Interface | Purpose | Key Method |
|-----------|---------|------------|
| `IResolver` | Combined type and member resolution | Inherits both interfaces below |
| `ITypeResolver` | Resolves `TypeRef` to `TypeDef` | `TypeDef Resolve(TypeRef, ModuleDef)` |
| `IMemberRefResolver` | Resolves `MemberRef` to `MethodDef`/`FieldDef` | `IMemberForwarded Resolve(MemberRef)` |

**Sources:** [src/DotNet/IResolver.cs:1-35]()

### Resolution System Overview

```mermaid
graph TB
    subgraph "Client Code"
        Client["Client calls<br/>typeRef.Resolve() or<br/>memberRef.Resolve()"]
    end
    
    subgraph "Resolution Layer"
        TypeRef["TypeRef<br/>(external type reference)"]
        MemberRef["MemberRef<br/>(method/field reference)"]
        Resolver["Resolver<br/>Coordinates resolution"]
    end
    
    subgraph "Assembly Resolution"
        AsmResolver["IAssemblyResolver<br/>(finds assemblies)"]
        AssemblyDef["AssemblyDef<br/>(loaded assembly)"]
    end
    
    subgraph "Type Finding"
        TypeDefFinder["TypeDefFinder<br/>(efficient lookup)"]
        ExportedType["ExportedType<br/>(type forwarding)"]
    end
    
    subgraph "Result"
        TypeDef["TypeDef<br/>(actual type definition)"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
    end
    
    Client --> TypeRef
    Client --> MemberRef
    
    TypeRef --> Resolver
    MemberRef --> Resolver
    
    Resolver --> AsmResolver
    AsmResolver --> AssemblyDef
    
    Resolver --> TypeDefFinder
    Resolver --> ExportedType
    
    TypeDefFinder --> TypeDef
    ExportedType --> TypeDef
    
    TypeRef -.resolved to.-> TypeDef
    MemberRef -.resolved to.-> MethodDef
    MemberRef -.resolved to.-> FieldDef
    
    TypeDef --> MethodDef
    TypeDef --> FieldDef
```

**Sources:** [src/DotNet/Resolver.cs:1-163](), [src/DotNet/IResolver.cs:1-125]()

### Resolver Class Structure

The `Resolver` class is the central coordinator for all resolution operations:

```mermaid
classDiagram
    class Resolver {
        -IAssemblyResolver assemblyResolver
        +bool ProjectWinMDRefs
        +Resolve(TypeRef, ModuleDef) TypeDef
        +Resolve(MemberRef) IMemberForwarded
        -ResolveExportedType() TypeDef
        -FindExportedType() ExportedType
        -GetDeclaringType() TypeDef
    }
    
    class IAssemblyResolver {
        <<interface>>
        +Resolve(IAssembly, ModuleDef) AssemblyDef
    }
    
    class NullResolver {
        +Resolve() null
    }
    
    Resolver --> IAssemblyResolver : uses
    NullResolver ..|> IAssemblyResolver : implements
    NullResolver ..|> IResolver : implements
```

The `Resolver` constructor requires an `IAssemblyResolver` instance to locate assemblies. The `ProjectWinMDRefs` property (enabled by default) automatically converts Windows Runtime type references to their CLR equivalents before resolution.

**Sources:** [src/DotNet/Resolver.cs:10-30](), [src/DotNet/NullResolver.cs:1-25]()

---

## TypeRef Resolution Process

`TypeRef` represents a reference to a type that may be defined in another assembly or module. Resolution converts this reference into the actual `TypeDef`.

### Resolution Scopes

The `ResolutionScope` property of a `TypeRef` determines where to search for the type:

| Resolution Scope Type | Description | Resolution Strategy |
|----------------------|-------------|---------------------|
| `AssemblyRef` | Type is in an external assembly | Resolve assembly, then search for type |
| `ModuleDef` | Type is in a specific module | Search directly in that module |
| `ModuleRef` | Type is in a module within same assembly | Find module by name, then search |
| `TypeRef` | Nested type | Resolve parent type first, then find nested type |
| `null` | Type is in current module | Search current module's types and ExportedTypes |

**Sources:** [src/DotNet/TypeRef.cs:94-112](), [src/DotNet/Resolver.cs:32-74]()

### TypeRef Resolution Flowchart

```mermaid
flowchart TD
    Start["TypeRef.Resolve(sourceModule)"] --> GetResolver["Get Resolver from<br/>module.Context"]
    GetResolver --> ProjectWinMD{"ProjectWinMDRefs<br/>enabled?"}
    
    ProjectWinMD -->|Yes| ConvertWinMD["WinMDHelpers.ToCLR()<br/>Convert WinRT to CLR types"]
    ProjectWinMD -->|No| GetNonNested
    ConvertWinMD --> GetNonNested["TypeRef.GetNonNestedTypeRef()<br/>Get top-level TypeRef"]
    
    GetNonNested --> CheckScope{"Check<br/>ResolutionScope"}
    
    CheckScope -->|AssemblyRef| ResolveAsm["assemblyResolver.Resolve()<br/>Get AssemblyDef"]
    CheckScope -->|ModuleDef| SearchModule["Search directly in<br/>ModuleDef"]
    CheckScope -->|ModuleRef| FindModule["Find module in<br/>current assembly"]
    CheckScope -->|null| SearchCurrent["Search current module"]
    
    ResolveAsm --> SearchTypes["asm.Find(typeRef)"]
    SearchModule --> SearchTypes
    FindModule --> SearchTypes
    SearchCurrent --> SearchTypes
    
    SearchTypes --> Found1{"TypeDef<br/>found?"}
    Found1 -->|Yes| ReturnDef["Return TypeDef"]
    Found1 -->|No| SearchExported["ResolveExportedType()<br/>Check ExportedTypes"]
    
    SearchExported --> Found2{"TypeDef<br/>found?"}
    Found2 -->|Yes| ReturnDef
    Found2 -->|No| ReturnNull["Return null"]
```

**Sources:** [src/DotNet/Resolver.cs:32-74](), [src/DotNet/TypeRef.cs:244-248]()

### Resolution with Nested Types

When a `TypeRef` references a nested type, its `ResolutionScope` points to the parent `TypeRef`. The resolution process must first resolve the parent type, then search for the nested type within it.

```mermaid
flowchart LR
    TR3["TypeRef<br/>InnerClass<br/>scope=TypeRef(Nested)"] --> TR2["TypeRef<br/>Nested<br/>scope=TypeRef(Outer)"]
    TR2 --> TR1["TypeRef<br/>Outer<br/>scope=AssemblyRef"]
    TR1 --> Asm["Resolve assembly"]
    Asm --> TD1["TypeDef: Outer"]
    TD1 --> TD2["TypeDef: Outer/Nested"]
    TD2 --> TD3["TypeDef: Outer/Nested/InnerClass"]
```

The `TypeRef.GetNonNestedTypeRef()` method traverses this chain to find the top-level `TypeRef`, which is then used to determine the assembly to search.

**Sources:** [src/DotNet/TypeRef.cs:271-285](), [src/DotNet/Resolver.cs:39-41]()

---

## MemberRef Resolution Process

`MemberRef` represents a reference to a method or field, potentially in an external type. Resolution converts this to a `MethodDef` or `FieldDef`.

### MemberRef Resolution Flowchart

```mermaid
flowchart TD
    Start["MemberRef.Resolve()"] --> GetResolver["Get Resolver from<br/>module.Context"]
    GetResolver --> ProjectWinMD{"ProjectWinMDRefs<br/>enabled?"}
    
    ProjectWinMD -->|Yes| ConvertWinMD["WinMDHelpers.ToCLR()<br/>Convert WinRT member"]
    ProjectWinMD -->|No| GetParent
    ConvertWinMD --> GetParent["Get MemberRef.Class<br/>(IMemberRefParent)"]
    
    GetParent --> CheckParent{"Parent<br/>type?"}
    
    CheckParent -->|MethodDef| ReturnMethod["Return MethodDef directly<br/>(varargs scenario)"]
    CheckParent -->|TypeSpec| GetScopeType["Get TypeSpec.ScopeType"]
    CheckParent -->|TypeDef| ResolveInType
    CheckParent -->|TypeRef| ResolveTypeRef["Resolve(TypeRef, module)"]
    CheckParent -->|ModuleRef| GetGlobalType["Get global type<br/>from module"]
    
    GetScopeType --> ResolveInType
    ResolveTypeRef --> ResolveInType["GetDeclaringType()<br/>Get TypeDef"]
    GetGlobalType --> ResolveInType
    
    ResolveInType --> TypeDefFound{"TypeDef<br/>found?"}
    TypeDefFound -->|No| ReturnNull["Return null"]
    TypeDefFound -->|Yes| ResolveMember["typeDef.Resolve(memberRef)"]
    
    ResolveMember --> IsField{"Is<br/>field?"}
    IsField -->|Yes| ReturnField["Return FieldDef"]
    IsField -->|No| ReturnMethod2["Return MethodDef"]
```

**Sources:** [src/DotNet/Resolver.cs:115-161](), [src/DotNet/MemberRef.cs:311-331]()

### Member Resolution Parent Types

The `MemberRef.Class` property (an `IMemberRefParent`) can have several different types:

| Parent Type | Meaning | Resolution Approach |
|-------------|---------|---------------------|
| `TypeDef` | Member is in this type | Search directly in type |
| `TypeRef` | Member is in external type | Resolve `TypeRef` first, then search |
| `TypeSpec` | Member is in generic instantiation | Get `ScopeType`, resolve it, then search |
| `ModuleRef` | Member is in global type | Find global type of referenced module |
| `MethodDef` | Varargs method reference | Return the `MethodDef` directly |

**Sources:** [src/DotNet/MemberRef.cs:115-134](), [src/DotNet/Resolver.cs:126-161]()

### Generic Type Instantiation Handling

When a `MemberRef` references a member of a generic type instantiation (e.g., `List<int>.Add`), the `Class` property is a `TypeSpec` whose `TypeSig` is a `GenericInstSig`:

```mermaid
graph LR
    MemberRef["MemberRef<br/>Name='Add'"] --> TypeSpec["TypeSpec<br/>Class property"]
    TypeSpec --> GenericInstSig["GenericInstSig<br/>List&lt;int&gt;"]
    GenericInstSig --> GenericType["GenericType<br/>List&lt;T&gt;"]
    GenericType --> Resolve["Resolve to<br/>TypeDef"]
    Resolve --> SearchMethods["Search methods<br/>in TypeDef"]
```

The resolver extracts the `ScopeType` from the `TypeSpec`, which strips away the generic arguments, then resolves that to get the `TypeDef` containing the member definitions.

**Sources:** [src/DotNet/Resolver.cs:130-131](), [src/DotNet/TypeSpec.cs:64-80]()

---

## ExportedType and Type Forwarding

`ExportedType` represents a type that has been moved to another assembly (type forwarding). When a `TypeRef` cannot be found in the expected assembly, the resolution system checks the assembly's `ExportedTypes` to follow forwarding chains.

### Type Forwarding Chain Resolution

```mermaid
flowchart TD
    Start["Search for TypeRef<br/>in Assembly A"] --> NotFound{"TypeDef<br/>found?"}
    NotFound -->|Yes| Done["Return TypeDef"]
    NotFound -->|No| FindExported["FindExportedType()<br/>Search ExportedTypes"]
    
    FindExported --> ExportedFound{"ExportedType<br/>found?"}
    ExportedFound -->|No| ReturnNull["Return null"]
    ExportedFound -->|Yes| CheckForwarder{"IsForwarder<br/>flag set?"}
    
    CheckForwarder -->|No| ReturnNull
    CheckForwarder -->|Yes| GetImpl["Get Implementation<br/>(AssemblyRef)"]
    
    GetImpl --> ResolveAsm["assemblyResolver.Resolve()<br/>Get Assembly B"]
    ResolveAsm --> SearchB["Search for TypeRef<br/>in Assembly B"]
    
    SearchB --> FoundB{"TypeDef<br/>found?"}
    FoundB -->|Yes| Done
    FoundB -->|No| FindExportedB["Check Assembly B's<br/>ExportedTypes"]
    
    FindExportedB --> Loop["Loop up to 30 times<br/>to prevent infinite chains"]
    Loop --> Done
```

**Sources:** [src/DotNet/Resolver.cs:76-95](), [src/DotNet/ExportedType.cs:503-536]()

### ExportedType Structure

An `ExportedType` contains:

| Property | Description |
|----------|-------------|
| `TypeName` | Name of the forwarded type |
| `TypeNamespace` | Namespace of the forwarded type |
| `Implementation` | Where the type is now located (usually `AssemblyRef`) |
| `IsForwarder` | `true` if type has been moved (`TypeAttributes.Forwarder` flag) |
| `DeclaringType` | If nested, the parent `ExportedType` |

The `Implementation` can be:
- `AssemblyRef`: Type moved to external assembly
- `FileDef`: Type is in another file within the same assembly
- `ExportedType`: Nested type within another forwarded type

**Sources:** [src/DotNet/ExportedType.cs:150-245]()

### Type Forwarding Example

When .NET Framework 4.0 introduced the `System.Core.dll` assembly, many types were moved from `mscorlib.dll`. The old `mscorlib.dll` contains `ExportedType` entries:

```
ExportedType: System.Linq.Enumerable
  TypeName: "Enumerable"
  TypeNamespace: "System.Linq"
  Implementation: AssemblyRef("System.Core, Version=4.0.0.0, ...")
  IsForwarder: true
```

When resolving a `TypeRef` to `System.Linq.Enumerable` against the old `mscorlib.dll`, the resolver:
1. Fails to find the type in `mscorlib.dll`
2. Finds the `ExportedType` entry
3. Resolves the `System.Core` assembly
4. Searches for the type in `System.Core`
5. Returns the `TypeDef` from `System.Core`

**Sources:** [src/DotNet/ExportedType.cs:469-483]()

---

## Type Finding and Caching

The `TypeDefFinder` class provides efficient type lookup with optional caching, used internally by `ModuleDef` and during resolution.

### TypeDefFinder Architecture

```mermaid
graph TB
    subgraph "Public API"
        FindByName["Find(string fullName, bool isReflection)"]
        FindByRef["Find(TypeRef)"]
    end
    
    subgraph "Cache Enabled Mode"
        RefCache["typeRefCache<br/>Dictionary&lt;ITypeDefOrRef, TypeDef&gt;"]
        NameCache["normalNameCache<br/>Dictionary&lt;string, TypeDef&gt;"]
        ReflCache["reflectionNameCache<br/>Dictionary&lt;string, TypeDef&gt;"]
        Enum["typeEnumerator<br/>Lazy enumeration"]
    end
    
    subgraph "Cache Disabled Mode"
        LinearSearch["O(n) linear search<br/>through all types"]
    end
    
    FindByName --> CacheCheck{"IsCacheEnabled?"}
    FindByRef --> CacheCheck
    
    CacheCheck -->|Yes| RefCache
    CacheCheck -->|Yes| NameCache
    CacheCheck -->|Yes| ReflCache
    
    RefCache --> Enum
    NameCache --> Enum
    ReflCache --> Enum
    
    CacheCheck -->|No| LinearSearch
    
    Enum --> LazyBuild["Build cache lazily<br/>as types are requested"]
```

**Sources:** [src/DotNet/TypeDefFinder.cs:1-280]()

### Cache vs. No-Cache Trade-offs

| Mode | First Lookup | Subsequent Lookups | Memory Usage | Use Case |
|------|--------------|-------------------|--------------|----------|
| Cache Enabled | O(1) - O(n) | O(1) | High | Multiple lookups, static module |
| Cache Disabled | O(n) | O(n) | Low | Single lookup, modified module |

The cache is **lazy**: it builds incrementally as types are requested. This means the first lookup might still need to scan types, but subsequent lookups are instant.

**Sources:** [src/DotNet/TypeDefFinder.cs:29-71]()

### TypeDefFinder in ModuleDef

`ModuleDef` uses `TypeDefFinder` with `EnableTypeDefFindCache` property:

```mermaid
graph LR
    ModuleDef["ModuleDef"] --> EnableCache["EnableTypeDefFindCache<br/>(default: false)"]
    EnableCache --> TypeDefFinder["TypeDefFinder<br/>(created on demand)"]
    
    Find1["module.Find(typeRef)"] --> TypeDefFinder
    Find2["module.Find(fullName, bool)"] --> TypeDefFinder
```

When `AssemblyResolver` loads an assembly, it enables the cache on all modules if `EnableTypeDefCache` is true (default), since these modules are not expected to be modified.

**Sources:** [src/DotNet/AssemblyResolver.cs:169-176](), [src/DotNet/AssemblyResolver.cs:252-260]()

---

## Resolution Failures and Error Handling

### Resolution Return Values

All resolution methods return `null` if resolution fails. Extension methods provide "throw" variants:

| Method | Return on Failure | Throws Exception |
|--------|-------------------|------------------|
| `TypeRef.Resolve()` | `null` | No |
| `TypeRef.ResolveThrow()` | N/A | `TypeResolveException` |
| `MemberRef.Resolve()` | `null` | No |
| `MemberRef.ResolveThrow()` | N/A | `MemberRefResolveException` |

**Sources:** [src/DotNet/TypeRef.cs:234-268](), [src/DotNet/MemberRef.cs:322-367]()

### NullResolver

The `NullResolver` class implements `IAssemblyResolver` and `IResolver` but always returns `null`. It's useful as a placeholder when resolution is not needed:

```mermaid
classDiagram
    class NullResolver {
        +static Instance
        +Resolve(IAssembly, ModuleDef) null
        +Resolve(TypeRef, ModuleDef) null
        +Resolve(MemberRef) null
    }
    
    NullResolver ..|> IAssemblyResolver
    NullResolver ..|> IResolver
```

Use `NullResolver.Instance` to avoid allocations.

**Sources:** [src/DotNet/NullResolver.cs:1-25]()

### Common Resolution Failure Scenarios

1. **Missing Assembly**: `AssemblyResolver` cannot locate the referenced assembly
   - Returns `null` from `TypeRef.Resolve()`
   - Check `AssemblyResolver` search paths

2. **Missing Type**: Assembly found but type not in it
   - Could be obfuscated/renamed
   - Type might be in `ExportedTypes` but forwarding chain is broken

3. **Missing Member**: Type found but member not in it
   - Signature mismatch (generic arguments, calling convention)
   - Member might be in base class (caller must search hierarchy)

4. **Nested Type Not Found**: Parent type resolves but nested type doesn't exist
   - The `GetNonNestedTypeRef()` chain might be malformed
   - Nested type might have been removed/renamed

**Sources:** [src/DotNet/Resolver.cs:32-95]()

---

## Resolution Context and WinMD Projection

### Generic Parameter Context

When reading signatures during resolution, dnlib uses `GenericParamContext` to provide context for `GenericVar` (type parameter) and `GenericMVar` (method parameter) resolution:

```mermaid
graph TB
    MemberRef["MemberRef in<br/>List&lt;int&gt;.Add"] --> GenericContext["GenericParamContext<br/>type=List&lt;T&gt;"]
    GenericContext --> ReadSig["Read signature"]
    ReadSig --> ResolveVar["Resolve !0<br/>to List&lt;T&gt;.T"]
```

The context is computed by `MemberRef.GetSignatureGenericParamContext()` and passed when reading signatures.

**Sources:** [src/DotNet/MemberRef.cs:372-385](), [src/DotNet/MemberRefMD.cs:497-514]()

### Windows Runtime Type Projection

When `Resolver.ProjectWinMDRefs` is enabled (default), Windows Runtime types are automatically converted to their CLR equivalents before resolution:

| Windows Runtime Type | CLR Type |
|---------------------|----------|
| `Windows.Foundation.DateTime` | `System.DateTimeOffset` |
| `Windows.Foundation.EventRegistrationToken` | `System.Runtime.InteropServices.WindowsRuntime.EventRegistrationToken` |
| `Windows.Foundation.HResult` | `System.Exception` |
| `Windows.Foundation.IReference<T>` | `System.Nullable<T>` |
| `Windows.UI.Color` | `System.Windows.Media.Color` |

This conversion happens via `WinMDHelpers.ToCLR()` before any resolution logic runs.

**Sources:** [src/DotNet/Resolver.cs:14-22](), [src/DotNet/Resolver.cs:36-37](), [src/DotNet/Resolver.cs:118-119]()

---

## Integration Points

### ModuleContext and Resolver

Each `ModuleDef` has an associated `ModuleContext`, which provides the `Resolver` instance:

```mermaid
graph LR
    ModuleDef["ModuleDef"] --> Context["ModuleContext"]
    Context --> Resolver["IResolver"]
    Context --> AsmResolver["IAssemblyResolver"]
    Resolver --> AsmResolver
```

The `ModuleContext` is typically shared across multiple modules in an assembly to share the resolver and assembly cache.

**Sources:** [src/DotNet/TypeRef.cs:244-247](), [src/DotNet/MemberRef.cs:316-318]()

### AssemblyResolver Integration

The `Resolver` class delegates assembly lookups to `IAssemblyResolver`:

```mermaid
sequenceDiagram
    participant Client
    participant TypeRef
    participant Resolver
    participant AssemblyResolver
    participant AssemblyDef
    
    Client->>TypeRef: Resolve()
    TypeRef->>Resolver: Resolve(typeRef, sourceModule)
    Resolver->>TypeRef: GetNonNestedTypeRef()
    Resolver->>AssemblyResolver: Resolve(assemblyRef, sourceModule)
    AssemblyResolver->>AssemblyDef: Load assembly
    AssemblyResolver-->>Resolver: Return AssemblyDef
    Resolver->>AssemblyDef: Find(typeRef)
    AssemblyDef-->>Resolver: Return TypeDef or null
    Resolver-->>TypeRef: Return TypeDef or null
    TypeRef-->>Client: Return TypeDef or null
```

**Sources:** [src/DotNet/Resolver.cs:32-48](), [src/DotNet/AssemblyResolver.cs:213-283]()

---

# Page: Signature Comparison (SigComparer)

# Signature Comparison (SigComparer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/AssemblyNameComparer.cs](src/DotNet/AssemblyNameComparer.cs)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/Importer.cs](src/DotNet/Importer.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/Pdb/Managed/DbiModule.cs](src/DotNet/Pdb/Managed/DbiModule.cs)
- [src/DotNet/Pdb/Managed/DbiNamespace.cs](src/DotNet/Pdb/Managed/DbiNamespace.cs)
- [src/DotNet/ReflectionExtensions.cs](src/DotNet/ReflectionExtensions.cs)
- [src/DotNet/SigComparer.cs](src/DotNet/SigComparer.cs)
- [src/DotNet/Utils.cs](src/DotNet/Utils.cs)

</details>



The `SigComparer` system provides semantic equality testing and hash code generation for .NET metadata entities including types, methods, fields, properties, and events. It enables comparing entities across different representations (e.g., `TypeRef` vs `TypeDef`, dnlib types vs `System.Reflection` types) with configurable comparison rules.

For information about resolving type and member references across assemblies, see [Type and Member Resolution](#6.2). For importing types from external sources, see [Importing Types (Importer)](#6.4).

**Sources:** [src/DotNet/SigComparer.cs:1-3700]()

---

## Core Concepts

### Semantic vs Reference Equality

The signature comparer performs **semantic equality** testing rather than simple reference equality. Two entities are semantically equal if they represent the same logical type, method, or field, even if they are different object instances or come from different modules.

**Example scenarios:**
- A `TypeRef` pointing to `System.Int32` equals a `TypeDef` defining `System.Int32`
- A method in module A equals the same method referenced from module B
- Generic type instantiations like `List<int>` can be compared structurally
- Types with different scopes (assemblies) can be compared ignoring scope information

### Cross-Representation Comparison

The comparer supports comparing:
- dnlib metadata entities (`TypeDef`, `TypeRef`, `TypeSpec`, `TypeSig`, etc.)
- `System.Reflection` types (`Type`, `MethodInfo`, `FieldInfo`, etc.)
- Mixed comparisons between dnlib and reflection types

This enables scenarios like finding a dnlib method that corresponds to a reflection `MethodInfo`.

**Sources:** [src/DotNet/SigComparer.cs:8-353](), [src/DotNet/SigComparer.cs:906-1065]()

---

## Main Components

```mermaid
graph TB
    subgraph "Equality Comparers"
        TypeEqCmp["TypeEqualityComparer<br/>IEqualityComparer&lt;IType&gt;"]
        MethodEqCmp["MethodEqualityComparer<br/>IEqualityComparer&lt;IMethod&gt;"]
        FieldEqCmp["FieldEqualityComparer<br/>IEqualityComparer&lt;IField&gt;"]
        PropertyEqCmp["PropertyEqualityComparer<br/>IEqualityComparer&lt;PropertyDef&gt;"]
        EventEqCmp["EventEqualityComparer<br/>IEqualityComparer&lt;EventDef&gt;"]
        SigEqCmp["SignatureEqualityComparer<br/>IEqualityComparer&lt;CallingConventionSig&gt;"]
    end
    
    subgraph "Core Engine"
        SigComparer["SigComparer (struct)<br/>Main comparison logic"]
        Options["SigComparerOptions (enum)<br/>Comparison flags"]
    end
    
    TypeEqCmp --> SigComparer
    MethodEqCmp --> SigComparer
    FieldEqCmp --> SigComparer
    PropertyEqCmp --> SigComparer
    EventEqCmp --> SigComparer
    SigEqCmp --> SigComparer
    
    SigComparer --> Options
    
    subgraph "Usage Contexts"
        Dictionaries["Dictionary keys"]
        Resolvers["Type/member resolution"]
        ImporterUsage["Type importing"]
    end
    
    TypeEqCmp -.used in.-> Dictionaries
    MethodEqCmp -.used in.-> Dictionaries
    SigComparer -.used by.-> Resolvers
    SigComparer -.used by.-> ImporterUsage
```

**Sources:** [src/DotNet/SigComparer.cs:8-353](), [src/DotNet/SigComparer.cs:524-884]()

### SigComparer Struct

The core comparison engine is the `SigComparer` struct. It is designed as a lightweight struct that can be created on-demand for comparison operations.

| Property | Type | Description |
|----------|------|-------------|
| `options` | `SigComparerOptions` | Flags controlling comparison behavior |
| `recursionCounter` | `RecursionCounter` | Prevents infinite recursion in cyclic type graphs |
| `genericArguments` | `GenericArguments` | Context for substituting generic parameters |
| `sourceModule` | `ModuleDef` | Optional module context for resolution |

**Key Methods:**

```
bool Equals(IType a, IType b)
bool Equals(IMethod a, IMethod b)
bool Equals(IField a, IField b)
bool Equals(PropertyDef a, PropertyDef b)
bool Equals(EventDef a, EventDef b)
bool Equals(CallingConventionSig a, CallingConventionSig b)

int GetHashCode(IType a)
int GetHashCode(IMethod a)
int GetHashCode(IField a)
// ... etc
```

**Sources:** [src/DotNet/SigComparer.cs:524-590](), [src/DotNet/SigComparer.cs:818-898]()

### Equality Comparer Classes

Pre-configured `IEqualityComparer<T>` implementations for use with .NET collections:

#### TypeEqualityComparer

```csharp
// Static instances
TypeEqualityComparer.Instance                    // Default comparison
TypeEqualityComparer.CaseInsensitive             // Case-insensitive names
TypeEqualityComparer.CompareReferenceInSameModule // Reference comparison for same-module defs
```

Implements: `IEqualityComparer<IType>`, `IEqualityComparer<TypeRef>`, `IEqualityComparer<TypeDef>`, `IEqualityComparer<TypeSpec>`, `IEqualityComparer<TypeSig>`, `IEqualityComparer<ExportedType>`

#### MethodEqualityComparer

```csharp
// Static instances
MethodEqualityComparer.CompareDeclaringTypes              // Compare declaring type
MethodEqualityComparer.DontCompareDeclaringTypes          // Ignore declaring type
MethodEqualityComparer.CaseInsensitiveCompareDeclaringTypes
MethodEqualityComparer.CaseInsensitiveDontCompareDeclaringTypes
MethodEqualityComparer.CompareReferenceInSameModule
```

#### FieldEqualityComparer

Similar to `MethodEqualityComparer` with the same static instances.

#### PropertyEqualityComparer and EventEqualityComparer

Follow the same pattern with options for comparing or ignoring declaring types.

#### SignatureEqualityComparer

```csharp
SignatureEqualityComparer.Instance        // Default comparison
SignatureEqualityComparer.CaseInsensitive // Case-insensitive names
```

Compares `MethodSig`, `FieldSig`, `PropertySig`, `LocalSig`, and `GenericInstMethodSig`.

**Sources:** [src/DotNet/SigComparer.cs:11-76](), [src/DotNet/SigComparer.cs:81-132](), [src/DotNet/SigComparer.cs:137-200](), [src/DotNet/SigComparer.cs:205-244](), [src/DotNet/SigComparer.cs:249-288](), [src/DotNet/SigComparer.cs:293-353]()

---

## Comparison Options (SigComparerOptions)

The `SigComparerOptions` enum provides fine-grained control over comparison behavior through combinable flags.

```mermaid
graph LR
    subgraph "Scope Options"
        DontCompareTypeScope["DontCompareTypeScope"]
        CompareAssemblyPublicKeyToken["CompareAssemblyPublicKeyToken"]
        CompareAssemblyVersion["CompareAssemblyVersion"]
        CompareAssemblyLocale["CompareAssemblyLocale"]
    end
    
    subgraph "Declaring Type Options"
        CompareMethodFieldDeclaringType["CompareMethodFieldDeclaringType"]
        ComparePropertyDeclaringType["ComparePropertyDeclaringType"]
        CompareEventDeclaringType["CompareEventDeclaringType"]
    end
    
    subgraph "Signature Options"
        CompareSentinelParams["CompareSentinelParams"]
        DontCompareReturnType["DontCompareReturnType"]
        RawSignatureCompare["RawSignatureCompare"]
        IgnoreModifiers["IgnoreModifiers"]
    end
    
    subgraph "Name Options"
        CaseInsensitiveAll["CaseInsensitiveAll"]
        CaseInsensitiveTypeNames["CaseInsensitiveTypeNames"]
        CaseInsensitiveMethodFieldNames["CaseInsensitiveMethodFieldNames"]
    end
    
    subgraph "Special Behavior"
        PrivateScopeIsComparable["PrivateScopeIsComparable"]
        TypeRefCanReferenceGlobalType["TypeRefCanReferenceGlobalType"]
        MscorlibIsNotSpecial["MscorlibIsNotSpecial"]
        DontProjectWinMDRefs["DontProjectWinMDRefs"]
        DontCheckTypeEquivalence["DontCheckTypeEquivalence"]
        ReferenceCompareForMemberDefsInSameModule["ReferenceCompareForMemberDefsInSameModule"]
    end
```

### Commonly Used Options

| Option | Description | Default |
|--------|-------------|---------|
| `DontCompareTypeScope` | Ignore assembly/module scope when comparing types | No |
| `CompareMethodFieldDeclaringType` | Compare the declaring type of methods/fields | No |
| `CaseInsensitiveAll` | Case-insensitive comparison for all names | No |
| `CompareAssemblyPublicKeyToken` | Compare public key tokens | No |
| `CompareAssemblyVersion` | Compare assembly versions | No |
| `RawSignatureCompare` | Bit-by-bit signature comparison (matches CLR) | No |
| `IgnoreModifiers` | Ignore required/optional modifiers | No |

### Scope Comparison Options

Control how type scopes (assemblies and modules) are compared:

**DontCompareTypeScope (0x1):**
- When set, ignores the assembly/module containing the type
- Useful for comparing types by name only, regardless of origin

**CompareAssemblyPublicKeyToken (0x20):**
- Compares assembly public key tokens
- Important for strong-named assemblies

**CompareAssemblyVersion (0x40):**
- Compares assembly version numbers
- Typically combined with public key token comparison

**CompareAssemblyLocale (0x80):**
- Compares assembly culture/locale
- Rarely needed for most scenarios

**Sources:** [src/DotNet/SigComparer.cs:359-519]()

### Declaring Type Options

Control whether to compare the declaring type of members:

**CompareMethodFieldDeclaringType (0x2):**
- Compares the declaring type for methods and fields
- When not set, only compares name and signature

**ComparePropertyDeclaringType (0x4):**
- Compares the declaring type for properties

**CompareEventDeclaringType (0x8):**
- Compares the declaring type for events

**CompareDeclaringTypes:**
- Convenience flag combining all declaring type options

**Sources:** [src/DotNet/SigComparer.cs:365-383]()

### Signature Options

Control how method and field signatures are compared:

**CompareSentinelParams (0x10):**
- Includes parameters after a sentinel in method signature comparison
- Should NOT be enabled when comparing against `System.Reflection.MethodInfo` (sentinel params unavailable)

**DontCompareReturnType (0x200):**
- Ignores method/property return types
- Useful for finding overloads regardless of return type

**RawSignatureCompare (0x40000):**
- Performs bit-by-bit signature comparison including metadata tokens
- Matches CLR's exact comparison behavior
- More restrictive than semantic comparison

**IgnoreModifiers (0x80000):**
- Ignores `modreq` and `modopt` when comparing `TypeSig`s
- Already ignored when comparing `TypeSig` with `TypeRef`

**Sources:** [src/DotNet/SigComparer.cs:386-488]()

### Case Sensitivity Options

Control name comparison case sensitivity:

**CaseInsensitiveTypeNamespaces (0x800):**
- Type namespaces are case-insensitive

**CaseInsensitiveTypeNames (0x1000):**
- Type names (excluding namespaces) are case-insensitive

**CaseInsensitiveMethodFieldNames (0x2000):**
- Method and field names are case-insensitive

**CaseInsensitivePropertyNames (0x4000):**
- Property names are case-insensitive

**CaseInsensitiveEventNames (0x8000):**
- Event names are case-insensitive

**CaseInsensitiveAll:**
- Convenience flag combining all case-insensitive options

**Sources:** [src/DotNet/SigComparer.cs:421-457]()

### Special Behavior Options

**PrivateScopeIsComparable (0x30000):**
- Allows `PrivateScope` members to compare equal to `MemberRef`
- By default, private scope members don't compare equal to references

**TypeRefCanReferenceGlobalType (0x100):**
- Allows `TypeRef` and `ExportedType` to reference the global `<Module>` type

**MscorlibIsNotSpecial (0x100000):**
- Treats system library (mscorlib/System.Runtime) like any other assembly
- By default, all system library versions compare equal

**DontProjectWinMDRefs (0x200000):**
- Don't project WinMD references to CLR types
- By default, WinMD types are projected to equivalent CLR types

**DontCheckTypeEquivalence (0x400000):**
- Ignores type equivalence attributes (e.g., `TypeIdentifierAttribute`)
- Starting with .NET 4.0, two different types can be equivalent

**IgnoreMultiDimensionalArrayLowerBoundsAndSizes (0x800000):**
- Ignores lower bounds and sizes when comparing multi-dimensional arrays

**ReferenceCompareForMemberDefsInSameModule (0x1000000):**
- Uses reference equality for `MemberDef`s in the same module
- Performance optimization when comparing within a single module

**Sources:** [src/DotNet/SigComparer.cs:459-519]()

---

## Usage Patterns

### Basic Type Comparison

```csharp
// Compare two types
TypeRef typeRef = ...;
TypeDef typeDef = ...;
var comparer = new SigComparer(0);
if (comparer.Equals(typeRef, typeDef))
    Console.WriteLine("Types are equal");

// Using pre-configured comparer
if (new SigComparer(SigComparerOptions.CaseInsensitiveAll).Equals(typeRef, typeDef))
    Console.WriteLine("Types are equal (case-insensitive)");
```

### Using as Dictionary Key Comparer

```csharp
// Create a dictionary with type keys
var typeDict = new Dictionary<IType, string>(TypeEqualityComparer.Instance);
typeDict[someType] = "value";

// Case-insensitive type dictionary
var caseInsensitiveDict = new Dictionary<IType, string>(
    TypeEqualityComparer.CaseInsensitive);

// Method dictionary comparing declaring types
var methodDict = new Dictionary<IMethod, int>(
    MethodEqualityComparer.CompareDeclaringTypes);
```

### Comparing Methods with Options

```csharp
// Compare methods ignoring declaring type
var options = 0; // DontCompareDeclaringTypes
var comparer = new SigComparer(options);
if (comparer.Equals(method1, method2))
    Console.WriteLine("Methods have same signature");

// Compare including declaring type
options = SigComparerOptions.CompareMethodFieldDeclaringType;
comparer = new SigComparer(options);
if (comparer.Equals(method1, method2))
    Console.WriteLine("Methods are identical");

// Compare ignoring return type
options = SigComparerOptions.DontCompareReturnType;
comparer = new SigComparer(options);
if (comparer.Equals(method1, method2))
    Console.WriteLine("Methods have same parameters");
```

### Comparing with System.Reflection

```csharp
// Compare dnlib type with System.Type
TypeRef typeRef = ...;
Type reflectionType = typeof(System.String);
var comparer = new SigComparer(0);
if (comparer.Equals(typeRef, reflectionType))
    Console.WriteLine("Same type");

// Compare dnlib method with System.Reflection.MethodInfo
MethodDef methodDef = ...;
MethodInfo methodInfo = ...;
if (comparer.Equals(methodDef, methodInfo))
    Console.WriteLine("Same method");
```

### Assembly-Aware Comparison

```csharp
// Compare types from different assemblies
var options = SigComparerOptions.CompareAssemblyPublicKeyToken |
              SigComparerOptions.CompareAssemblyVersion;
var comparer = new SigComparer(options);
if (comparer.Equals(type1, type2))
    Console.WriteLine("Same type in same assembly version");

// Ignore assembly differences
options = SigComparerOptions.DontCompareTypeScope;
comparer = new SigComparer(options);
if (comparer.Equals(type1, type2))
    Console.WriteLine("Same type name, regardless of assembly");
```

**Sources:** [src/DotNet/SigComparer.cs:818-898](), [src/DotNet/SigComparer.cs:906-1065](), [README.md:347-375]()

---

## Comparison Process

### Type Comparison Flow

```mermaid
graph TB
    Start["Equals(IType a, IType b)"]
    RefCheck{"a == b?"}
    NullCheck{"Either null?"}
    RecursionCheck{"Increment<br/>recursion counter"}
    TypeCheck{"Determine<br/>type kinds"}
    
    Start --> RefCheck
    RefCheck -->|Yes| ReturnTrue[Return true]
    RefCheck -->|No| NullCheck
    NullCheck -->|Yes| ReturnFalse[Return false]
    NullCheck -->|No| RecursionCheck
    RecursionCheck -->|Max depth| ReturnFalse
    RecursionCheck -->|OK| TypeCheck
    
    TypeCheck --> TypeDefVsTypeDef["TypeDef vs TypeDef"]
    TypeCheck --> TypeRefVsTypeRef["TypeRef vs TypeRef"]
    TypeCheck --> TypeDefVsTypeRef["TypeDef vs TypeRef"]
    TypeCheck --> TypeSigComparison["TypeSig comparison"]
    TypeCheck --> ExportedTypeComparison["ExportedType comparison"]
    
    TypeDefVsTypeDef --> CompareScope["Compare scope<br/>(if enabled)"]
    CompareScope --> CompareNamespace["Compare namespace<br/>(with case sensitivity)"]
    CompareNamespace --> CompareName["Compare name<br/>(with case sensitivity)"]
    CompareName --> CompareNesting["Compare nesting"]
    
    TypeDefVsTypeRef --> ResolveTypeRef["Resolve TypeRef<br/>if needed"]
    ResolveTypeRef --> CheckEquivalence["Check type<br/>equivalence"]
    CheckEquivalence --> CompareScope
    
    TypeSigComparison --> CompareElementType["Compare ElementType"]
    CompareElementType --> CompareNextSig["Compare Next<br/>(for modifiers)"]
    CompareNextSig --> CompareGenericArgs["Compare generic args<br/>(if applicable)"]
```

**Sources:** [src/DotNet/SigComparer.cs:906-1065](), [src/DotNet/SigComparer.cs:1066-1566]()

### Method Comparison Flow

```mermaid
graph TB
    Start["Equals(IMethod a, IMethod b)"]
    RefCheck{"a == b?"}
    NullCheck{"Either null?"}
    SameModule{"Same module?<br/>ReferenceCompare enabled?"}
    CompareDeclaringType{"CompareDeclaringType<br/>enabled?"}
    
    Start --> RefCheck
    RefCheck -->|Yes| ReturnTrue[Return true]
    RefCheck -->|No| NullCheck
    NullCheck -->|Yes| ReturnFalse[Return false]
    NullCheck -->|No| SameModule
    SameModule -->|Yes| UseRefEquality["Use reference equality"]
    SameModule -->|No| CompareDeclaringType
    
    CompareDeclaringType -->|Yes| CompareDeclType["Compare declaring types"]
    CompareDeclaringType -->|No| CompareName
    CompareDeclType --> CompareName["Compare name<br/>(with case sensitivity)"]
    
    CompareName --> CompareCallingConv["Compare calling<br/>convention"]
    CompareCallingConv --> CompareGenParamCount["Compare generic<br/>param count"]
    CompareGenParamCount --> CompareRetType["Compare return type<br/>(if not disabled)"]
    CompareRetType --> CompareParamCount["Compare param count"]
    CompareParamCount --> CompareParams["Compare each param type"]
    CompareParams --> CompareSentinel["Compare sentinel params<br/>(if enabled)"]
    CompareSentinel --> CompareGenericInst["Compare generic<br/>instantiation<br/>(if MethodSpec)"]
```

**Sources:** [src/DotNet/SigComparer.cs:1834-1950](), [src/DotNet/SigComparer.cs:2049-2225]()

### Name Comparison with Case Sensitivity

The comparer provides separate case sensitivity control for different name categories:

```mermaid
graph LR
    subgraph "Name Comparison Functions"
        TypeNamespace["Equals_TypeNamespaces"]
        TypeName["Equals_TypeNames"]
        MethodFieldName["Equals_MethodFieldNames"]
        PropertyName["Equals_PropertyNames"]
        EventName["Equals_EventNames"]
    end
    
    subgraph "Options Check"
        CaseInsensitiveTypeNamespaces
        CaseInsensitiveTypeNames
        CaseInsensitiveMethodFieldNames
        CaseInsensitivePropertyNames
        CaseInsensitiveEventNames
    end
    
    TypeNamespace --> CaseInsensitiveTypeNamespaces
    TypeName --> CaseInsensitiveTypeNames
    MethodFieldName --> CaseInsensitiveMethodFieldNames
    PropertyName --> CaseInsensitivePropertyNames
    EventName --> CaseInsensitiveEventNames
    
    CaseInsensitiveTypeNamespaces -->|Yes| OrdinalIgnoreCase["StringComparison.OrdinalIgnoreCase"]
    CaseInsensitiveTypeNamespaces -->|No| UTF8StringEquals["UTF8String.Equals"]
```

**Sources:** [src/DotNet/SigComparer.cs:604-641]()

### Hash Code Generation

Hash codes are computed consistently with equality comparison:

```csharp
// Type hash code combines:
// - Namespace hash (case-sensitive or insensitive)
// - Name hash (case-sensitive or insensitive)
// - Declaring type hash (if nested)
// - Assembly/scope hash (if not disabled)

// Method hash code combines:
// - Declaring type hash (if enabled)
// - Method name hash
// - Calling convention
// - Generic parameter count
// - Return type hash (if not disabled)
// - Parameter type hashes
```

**Sources:** [src/DotNet/SigComparer.cs:2652-2826](), [src/DotNet/SigComparer.cs:2916-3063]()

---

## Special Cases and Edge Cases

### Type Forwarding and Resolution

When comparing types that might be forwarded (via `ExportedType`), the comparer can resolve them to their actual definitions:

```mermaid
graph TB
    CompareTypes["Compare TypeRef with TypeRef"]
    DirectCompare["Direct comparison"]
    Match{"Match?"}
    TryResolve["Resolve both TypeRefs<br/>to TypeDefs"]
    CompareDefs["Compare resolved<br/>TypeDefs"]
    
    CompareTypes --> DirectCompare
    DirectCompare --> Match
    Match -->|Yes| ReturnTrue[Return true]
    Match -->|No| TryResolve
    TryResolve --> CompareDefs
    CompareDefs --> CheckEquivalence["Check type equivalence<br/>(if enabled)"]
```

**Sources:** [src/DotNet/SigComparer.cs:687-716](), [src/DotNet/SigComparer.cs:752-774]()

### Generic Type Substitution

The comparer maintains a `GenericArguments` context for substituting generic parameters:

```csharp
// When comparing generic instantiations:
// List<T> where T is substituted with int
// The comparer resolves T to int before comparison
```

This is primarily used internally and controlled by the private `DontSubstituteGenericParameters` flag.

**Sources:** [src/DotNet/SigComparer.cs:657-660]()

### System Library (mscorlib) Special Handling

By default, all versions of the system library (mscorlib, System.Runtime) compare as equal:

```csharp
// mscorlib 2.0 == mscorlib 4.0 (by default)
// System.Runtime (.NET Framework) == System.Runtime (.NET Core) (by default)
```

This can be disabled with `SigComparerOptions.MscorlibIsNotSpecial`.

**Sources:** [src/DotNet/SigComparer.cs:2376-2412]()

### Type Equivalence

.NET 4.0+ supports type equivalence through attributes like `TypeIdentifierAttribute`:

```csharp
// Two different TypeDefs can be considered equivalent
// if they have appropriate type equivalence attributes
```

The comparer checks this via `TIAHelper.Equivalent(a, b)` unless `DontCheckTypeEquivalence` is set.

**Sources:** [src/DotNet/SigComparer.cs:727-749]()

### Raw Signature Comparison

When `RawSignatureCompare` is enabled, the comparer performs bit-by-bit comparison of metadata tokens rather than semantic comparison. This matches the CLR's exact behavior but is more restrictive.

**Sources:** [src/DotNet/SigComparer.cs:481](), [src/DotNet/SigComparer.cs:563]()

---

## Integration with Resolution and Import

### Usage in Type Resolution

The resolver uses `SigComparer` to match `TypeRef` instances to `TypeDef` instances:

```mermaid
graph LR
    TypeRef["TypeRef to resolve"]
    Resolver["Resolver.Resolve()"]
    SearchModule["Search in module"]
    SigComparer["SigComparer.Equals"]
    TypeDef["Found TypeDef"]
    
    TypeRef --> Resolver
    Resolver --> SearchModule
    SearchModule --> SigComparer
    SigComparer -->|Match| TypeDef
```

**Sources:** Related to [6.2 Type and Member Resolution](#6.2)

### Usage in Importer

The `Importer` uses `SigComparer` internally when the `TryToUseDefs` options are enabled:

```csharp
// When importing, check if a TypeRef resolves to a TypeDef in the same module
ITypeDefOrRef TryResolve(TypeRef tr) {
    if (!TryToUseTypeDefs || tr is null)
        return tr;
    if (!IsThisModule(tr))
        return tr;
    var td = tr.Resolve();
    if (td is null || td.Module != module)
        return tr;
    return td; // Use TypeDef instead of TypeRef
}
```

**Sources:** [src/DotNet/Importer.cs:264-273](), [src/DotNet/Importer.cs:275-306]()

### Usage in Dictionary Lookups

When building caches or indexes, the equality comparers enable efficient lookups:

```csharp
// Example: TypeDef cache in AssemblyResolver
Dictionary<IType, TypeDef> typeDefCache = 
    new Dictionary<IType, TypeDef>(TypeEqualityComparer.Instance);

// Example: Method override lookup
Dictionary<IMethod, MethodDef> overrideMap = 
    new Dictionary<IMethod, MethodDef>(MethodEqualityComparer.CompareDeclaringTypes);
```

---

## Performance Considerations

### Struct Design

`SigComparer` is a struct, making it lightweight for temporary comparisons:

```csharp
// No allocation needed for comparison
if (new SigComparer(options).Equals(type1, type2))
    ...
```

### Recursion Counter

The `RecursionCounter` prevents infinite loops when comparing recursive or cyclic type structures:

```csharp
// Example: Generic type referencing itself
// class Node<T> { Node<T> next; }
```

**Sources:** [src/DotNet/SigComparer.cs:540](), [src/DotNet/SigComparer.cs:823-824]()

### Reference Comparison Optimization

When `ReferenceCompareForMemberDefsInSameModule` is enabled, the comparer uses reference equality for members in the same module, avoiding deep comparison:

```csharp
// Fast path: both in same module
if (a.Module == b.Module && ReferenceCompareForMemberDefsInSameModule)
    return a == b; // Reference equality
```

**Sources:** [src/DotNet/SigComparer.cs:1877-1883]()

### Hash Code Computation

Hash codes are computed without creating temporary objects, using direct hash combination:

```csharp
int hash = 0;
hash += GetHashCode_TypeNamespace(a.Namespace);
hash += GetHashCode_TypeName(a.Name);
// ... combine more hashes
```

**Sources:** [src/DotNet/SigComparer.cs:2652-2730]()

---

## Common Patterns and Examples

### Finding a Method by Signature

```csharp
// Find method matching a specific signature
var targetSig = MethodSig.CreateStatic(module.CorLibTypes.Void, module.CorLibTypes.Int32);
var targetName = "ProcessValue";

foreach (var method in typeDef.Methods) {
    var comparer = new SigComparer(SigComparerOptions.DontCompareReturnType);
    if (method.Name == targetName && 
        comparer.Equals(method.MethodSig, targetSig)) {
        // Found it
        break;
    }
}
```

### Deduplicating Type References

```csharp
// Build set of unique types
var uniqueTypes = new HashSet<IType>(TypeEqualityComparer.Instance);
foreach (var typeRef in module.GetTypeRefs()) {
    uniqueTypes.Add(typeRef);
}
```

### Comparing Across Assemblies

```csharp
// Check if two methods from different assemblies are the same
var options = SigComparerOptions.CompareMethodFieldDeclaringType |
              SigComparerOptions.CompareAssemblyPublicKeyToken;
var comparer = new SigComparer(options);

if (comparer.Equals(methodFromAssembly1, methodFromAssembly2)) {
    Console.WriteLine("Same method in different assemblies");
}
```

### Case-Insensitive Lookup

```csharp
// Find type ignoring case
var lookupDict = new Dictionary<IType, object>(
    TypeEqualityComparer.CaseInsensitive);

// Populate with types
foreach (var type in module.Types)
    lookupDict[type] = null;

// Lookup with different casing
var searchType = new TypeRefUser(module, "SYSTEM", "STRING", ...);
if (lookupDict.ContainsKey(searchType))
    Console.WriteLine("Found (case-insensitive)");
```

**Sources:** [src/DotNet/SigComparer.cs:8-353](), [README.md:347-375]()

---

## Summary

The `SigComparer` system provides:

1. **Semantic equality testing** for all .NET metadata entities
2. **Flexible comparison options** via `SigComparerOptions` flags
3. **Pre-configured equality comparers** for use with .NET collections
4. **Cross-representation comparison** between dnlib and `System.Reflection`
5. **Type forwarding support** through resolution and equivalence checking
6. **Performance optimizations** including struct design and reference comparison
7. **Integration** with resolution and import systems

The comparer is essential for type resolution, member lookup, and building efficient caches and indexes in metadata manipulation scenarios.

**Sources:** [src/DotNet/SigComparer.cs:1-3700](), [README.md:347-375]()

---

# Page: Importing Types (Importer)

# Importing Types (Importer)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/AssemblyNameComparer.cs](src/DotNet/AssemblyNameComparer.cs)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/Importer.cs](src/DotNet/Importer.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/Pdb/Managed/DbiModule.cs](src/DotNet/Pdb/Managed/DbiModule.cs)
- [src/DotNet/Pdb/Managed/DbiNamespace.cs](src/DotNet/Pdb/Managed/DbiNamespace.cs)
- [src/DotNet/ReflectionExtensions.cs](src/DotNet/ReflectionExtensions.cs)
- [src/DotNet/SigComparer.cs](src/DotNet/SigComparer.cs)
- [src/DotNet/Utils.cs](src/DotNet/Utils.cs)

</details>



## Purpose and Scope

The `Importer` class converts external types, methods, and fields into references that can be used within a target module. This includes importing from `System.Reflection` types (e.g., `Type`, `MethodInfo`, `FieldInfo`) and from other dnlib modules. The importer creates **references** (such as `TypeRef` and `MemberRef`), not copies of definitions.

For information about resolving these references back to their definitions, see [Type and Member Resolution](#6.2). For comparing types and signatures, see [Signature Comparison (SigComparer)](#6.3). For loading modules and assemblies, see [Loading Modules and Assemblies](#3.1).

---

## Core Concepts

### References vs Definitions

The `Importer` creates references to external types and members, not copies of their definitions:

- **Definitions** (`TypeDef`, `MethodDef`, `FieldDef`) - Actual type/member implementations that exist in a specific module
- **References** (`TypeRef`, `MemberRef`, `TypeSpec`) - References to types/members that may exist in other assemblies

When you import a type from `mscorlib`, the importer creates a `TypeRef` pointing to that type in `mscorlib`, not a copy of the `TypeDef`.

**Import Flow:**

```mermaid
graph LR
    SystemType["System.Type<br/>(mscorlib)"]
    SystemMethod["System.Reflection.MethodInfo"]
    SystemField["System.Reflection.FieldInfo"]
    
    ExternalTypeDef["TypeDef<br/>(Another Module)"]
    
    Importer["Importer"]
    
    TargetModule["Target ModuleDef"]
    
    TypeRef["TypeRef"]
    MemberRef["MemberRef<br/>(method/field)"]
    TypeSig["TypeSig"]
    AssemblyRef["AssemblyRef"]
    
    SystemType --> Importer
    SystemMethod --> Importer
    SystemField --> Importer
    ExternalTypeDef --> Importer
    
    Importer --> TypeRef
    Importer --> MemberRef
    Importer --> TypeSig
    Importer --> AssemblyRef
    
    TypeRef --> TargetModule
    MemberRef --> TargetModule
    TypeSig --> TargetModule
    AssemblyRef --> TargetModule
```

**Sources:** [src/DotNet/Importer.cs:1-700]()

---

## Importer Class Structure

### Construction

The `Importer` is a struct that requires a target `ModuleDef` and optionally accepts configuration options:

```mermaid
graph TB
    subgraph "Constructor Parameters"
        ModuleDef["ModuleDef<br/>(target module)"]
        Options["ImporterOptions<br/>(flags)"]
        GPContext["GenericParamContext<br/>(generic context)"]
        Mapper["ImportMapper<br/>(custom mapping)"]
    end
    
    Importer["Importer struct"]
    
    ModuleDef --> Importer
    Options -.optional.-> Importer
    GPContext -.optional.-> Importer
    Mapper -.optional.-> Importer
    
    subgraph "Internal State"
        TargetMod["module: ModuleDef"]
        RecCounter["recursionCounter"]
        Opts["options: ImporterOptions"]
        GP["gpContext: GenericParamContext"]
        Map["mapper: ImportMapper"]
    end
    
    Importer --> TargetMod
    Importer --> RecCounter
    Importer --> Opts
    Importer --> GP
    Importer --> Map
```

**Sources:** [src/DotNet/Importer.cs:96-167]()

### ImporterOptions Flags

| Flag | Description |
|------|-------------|
| `TryToUseTypeDefs` | Use `TypeDef` instead of `TypeRef` if the type is in the target module |
| `TryToUseMethodDefs` | Use `MethodDef` instead of `MemberRef` if the method is in the target module |
| `TryToUseFieldDefs` | Use `FieldDef` instead of `MemberRef` if the field is in the target module |
| `TryToUseDefs` | Combination of the above three flags |
| `TryToUseExistingAssemblyRefs` | Reuse existing `AssemblyRef` entries instead of creating duplicates |

**Sources:** [src/DotNet/Importer.cs:12-49]()

---

## Importing System.Reflection Types

### Type Import Methods

The `Importer` provides multiple methods for importing `System.Type`:

```mermaid
graph TB
    Type["System.Type"]
    
    Import["Import(Type)"]
    ImportAsTypeSig["ImportAsTypeSig(Type)"]
    ImportWithMods["Import(Type, requiredMods, optionalMods)"]
    
    Type --> Import
    Type --> ImportAsTypeSig
    Type --> ImportWithMods
    
    TypeRef["ITypeDefOrRef<br/>(TypeRef/TypeDef/TypeSpec)"]
    TypeSig["TypeSig<br/>(various sig types)"]
    
    Import --> TypeRef
    ImportAsTypeSig --> TypeSig
    ImportWithMods --> TypeRef
    
    subgraph "TypeSig Variants"
        CorLibTypeSig["CorLibTypeSig<br/>(int, string, etc.)"]
        ClassSig["ClassSig<br/>(reference types)"]
        ValueTypeSig["ValueTypeSig<br/>(value types)"]
        GenericInstSig["GenericInstSig<br/>(List&lt;T&gt;)"]
        PtrSig["PtrSig<br/>(pointers)"]
        SZArraySig["SZArraySig<br/>(T[])"]
        ByRefSig["ByRefSig<br/>(ref types)"]
        GenericVar["GenericVar<br/>(type params)"]
        GenericMVar["GenericMVar<br/>(method params)"]
    end
    
    TypeSig --> CorLibTypeSig
    TypeSig --> ClassSig
    TypeSig --> ValueTypeSig
    TypeSig --> GenericInstSig
    TypeSig --> PtrSig
    TypeSig --> SZArraySig
    TypeSig --> ByRefSig
    TypeSig --> GenericVar
    TypeSig --> GenericMVar
```

**Sources:** [src/DotNet/Importer.cs:169-262]()

### Type Import Implementation

**ElementType Mapping:**

The importer maps `System.Type` to dnlib type signatures based on element types:

| System.Type | ElementType | dnlib Type |
|-------------|-------------|------------|
| `typeof(int)` | `ElementType.I4` | `module.CorLibTypes.Int32` |
| `typeof(string)` | `ElementType.String` | `module.CorLibTypes.String` |
| `MyClass` | `ElementType.Class` | `new ClassSig(CreateTypeDefOrRef(type))` |
| `MyStruct` | `ElementType.ValueType` | `new ValueTypeSig(CreateTypeDefOrRef(type))` |
| `int*` | `ElementType.Ptr` | `new PtrSig(...)` |
| `int[]` | `ElementType.SZArray` | `new SZArraySig(...)` |
| `ref int` | `ElementType.ByRef` | `new ByRefSig(...)` |
| `List<int>` | `ElementType.GenericInst` | `new GenericInstSig(...)` |
| `T` (type param) | `ElementType.Var` | `new GenericVar(position, gpContext.Type)` |

**Sources:** [src/DotNet/Importer.cs:201-262](), [src/DotNet/ReflectionExtensions.cs:46-80]()

### Method Import

**Import Flow for Methods:**

```mermaid
graph TB
    MethodBase["System.Reflection.MethodBase<br/>(MethodInfo/ConstructorInfo)"]
    
    Import["Import(MethodBase)"]
    
    IsGeneric{"Is generic method<br/>instantiation?"}
    
    CreateMethodSpec["Create MethodSpec"]
    CreateMemberRef["Create MemberRef"]
    
    MethodBase --> Import
    Import --> IsGeneric
    
    IsGeneric -->|Yes| CreateMethodSpec
    IsGeneric -->|No| CreateMemberRef
    
    CreateMethodSig["CreateMethodSig(MethodBase)"]
    GenericInstMethodSig["CreateGenericInstMethodSig(MethodBase)"]
    
    CreateMethodSpec --> GenericInstMethodSig
    CreateMemberRef --> CreateMethodSig
    CreateMethodSpec --> CreateMethodSig
    
    MethodSpec["MethodSpec<br/>(generic method)"]
    MemberRef["MemberRef<br/>(method ref)"]
    MethodDef["MethodDef<br/>(if TryToUseMethodDefs)"]
    
    CreateMethodSpec --> MethodSpec
    CreateMemberRef --> MemberRef
    CreateMemberRef -.optimize.-> MethodDef
    
    TryResolveMethod["TryResolveMethod(MemberRef)"]
    MemberRef --> TryResolveMethod
    MethodSpec --> TryResolveMethod
```

**Sources:** [src/DotNet/Importer.cs:440-532]()

**Method Signature Creation:**

The importer creates `MethodSig` from `System.Reflection.MethodBase`:

1. **Calling Convention** - Determined from `MethodBase.CallingConvention` flags
2. **Return Type** - From `MethodInfo.ReturnParameter` (or `Void` for constructors)
3. **Parameters** - From `MethodBase.GetParameters()`
4. **Generic Parameters** - From `MethodBase.GetGenericArguments()` if generic method definition

**Sources:** [src/DotNet/Importer.cs:536-584]()

### Field Import

**Field Import Process:**

```mermaid
graph TB
    FieldInfo["System.Reflection.FieldInfo"]
    
    Import["Import(FieldInfo)"]
    
    GetDeclaringType["Get declaring type"]
    ImportDeclaringType["Import(DeclaringType)"]
    
    CreateFieldSig["Create FieldSig"]
    CreateMemberRef["Create MemberRef"]
    
    FieldInfo --> Import
    Import --> GetDeclaringType
    GetDeclaringType --> ImportDeclaringType
    ImportDeclaringType --> CreateFieldSig
    CreateFieldSig --> CreateMemberRef
    
    MemberRef["MemberRef<br/>(field ref)"]
    FieldDef["FieldDef<br/>(if TryToUseFieldDefs)"]
    
    CreateMemberRef --> MemberRef
    
    TryResolveField["TryResolveField(MemberRef)"]
    MemberRef --> TryResolveField
    TryResolveField -.optimize.-> FieldDef
```

**Sources:** [src/DotNet/Importer.cs:606-668]()

---

## Importing from Other Modules

The `Importer` can also import types and members from other dnlib modules, creating references in the target module:

### Import Methods for dnlib Types

```mermaid
graph TB
    subgraph "Source Types"
        TypeDef["TypeDef"]
        TypeRef["TypeRef"]
        TypeSpec["TypeSpec"]
        TypeSig["TypeSig"]
        MethodDef["MethodDef"]
        FieldDef["FieldDef"]
        MemberRef["MemberRef"]
    end
    
    ImportType["Import(IType)"]
    ImportMethodDef["Import(MethodDef)"]
    ImportFieldDef["Import(FieldDef)"]
    ImportMemberRef["Import(MemberRef)"]
    
    TypeDef --> ImportType
    TypeRef --> ImportType
    TypeSpec --> ImportType
    TypeSig --> ImportType
    
    MethodDef --> ImportMethodDef
    FieldDef --> ImportFieldDef
    MemberRef --> ImportMemberRef
    
    subgraph "Target Module References"
        NewTypeRef["TypeRef<br/>(in target)"]
        NewMemberRef["MemberRef<br/>(in target)"]
        NewTypeSig["TypeSig<br/>(in target)"]
        NewAssemblyRef["AssemblyRef<br/>(in target)"]
    end
    
    ImportType --> NewTypeRef
    ImportType --> NewTypeSig
    ImportMethodDef --> NewMemberRef
    ImportFieldDef --> NewMemberRef
    ImportMemberRef --> NewMemberRef
    
    NewTypeRef -.references.-> NewAssemblyRef
    NewMemberRef -.references.-> NewTypeRef
```

**Sources:** [src/DotNet/Importer.cs:670-1040]()

### Cross-Module Import Example Flow

When importing a `TypeDef` from another module:

1. **Create TypeRef** - Generate `TypeRef` with namespace, name, and resolution scope
2. **Create AssemblyRef** - Create or reuse `AssemblyRef` to the source assembly
3. **Handle Nested Types** - For nested types, recursively create enclosing `TypeRef`
4. **Update Row IDs** - Call `module.UpdateRowId()` to assign metadata tokens

**Sources:** [src/DotNet/Importer.cs:707-728]()

---

## ImportMapper for Custom Mapping

The `ImportMapper` abstract class allows customization of the import process:

```mermaid
graph TB
    ImportMapper["ImportMapper<br/>(abstract class)"]
    
    subgraph "Virtual Methods"
        MapTypeDef["Map(ITypeDefOrRef)"]
        MapFieldDef["Map(FieldDef)"]
        MapMethodDef["Map(MethodDef)"]
        MapMemberRef["Map(MemberRef)"]
        MapType["Map(Type)"]
    end
    
    ImportMapper --> MapTypeDef
    ImportMapper --> MapFieldDef
    ImportMapper --> MapMethodDef
    ImportMapper --> MapMemberRef
    ImportMapper --> MapType
    
    CustomImpl["Custom Implementation<br/>(user-defined)"]
    
    CustomImpl -.implements.-> ImportMapper
    
    subgraph "Use Cases"
        Renamed["Handle renamed types"]
        RefAsm["Use reference assemblies"]
        Obfuscated["Map obfuscated names"]
    end
    
    CustomImpl --> Renamed
    CustomImpl --> RefAsm
    CustomImpl --> Obfuscated
```

**Methods:**

| Method | Purpose |
|--------|---------|
| `Map(ITypeDefOrRef)` | Map renamed types to their new location |
| `Map(FieldDef)` | Map renamed fields |
| `Map(MethodDef)` | Map renamed methods |
| `Map(MemberRef)` | Map member references |
| `Map(Type)` | Override default `System.Type` resolution (e.g., use reference assemblies) |

**Sources:** [src/DotNet/Importer.cs:54-90]()

---

## Generic Parameter Context

The `GenericParamContext` provides context for resolving generic parameters during import:

```mermaid
graph TB
    GPContext["GenericParamContext"]
    
    Type["Type: ITypeDefOrRef<br/>(declaring type for generic vars)"]
    Method["Method: IMethod<br/>(declaring method for generic mvars)"]
    
    GPContext --> Type
    GPContext --> Method
    
    GenericVar["GenericVar<br/>(!T - type parameter)"]
    GenericMVar["GenericMVar<br/>(!!T - method parameter)"]
    
    Type -.used by.-> GenericVar
    Method -.used by.-> GenericMVar
    
    ImportAsTypeSig["ImportAsTypeSig(Type)"]
    
    GenericVar --> ImportAsTypeSig
    GenericMVar --> ImportAsTypeSig
```

When importing a type that references generic parameters (e.g., `T` in `List<T>`), the `GenericParamContext` determines which type or method the parameter belongs to.

**Sources:** [src/DotNet/Importer.cs:98](), [src/DotNet/Importer.cs:228-229]()

---

## Assembly and Module References

### Creating Resolution Scopes

When importing a type, the importer creates appropriate resolution scopes:

```mermaid
graph TB
    CreateScope["CreateScopeReference(Type)"]
    
    IsSameAssembly{"Type in same<br/>assembly?"}
    IsSameModule{"Type in same<br/>module?"}
    
    CreateScope --> IsSameAssembly
    
    IsSameAssembly -->|Yes| IsSameModule
    IsSameAssembly -->|No| CreateAsmRef
    
    IsSameModule -->|Yes| ModuleDef["Return ModuleDef"]
    IsSameModule -->|No| CreateModRef
    
    CreateModRef["Create ModuleRef"]
    CreateAsmRef["Create AssemblyRef"]
    
    TryReuse{"TryToUseExisting<br/>AssemblyRefs?"}
    
    CreateAsmRef --> TryReuse
    
    TryReuse -->|Yes| FindExisting["module.GetAssemblyRef(name)"]
    TryReuse -->|No| NewAsmRef["new AssemblyRefUser(...)"]
    
    FindExisting -->|Found| ExistingRef["Return existing"]
    FindExisting -->|Not found| NewAsmRef
```

**Resolution Scope Types:**

| Scope Type | When Used | Created By |
|------------|-----------|------------|
| `ModuleDef` | Type in same module | Return target module |
| `ModuleRef` | Type in different module, same assembly | `new ModuleRefUser(module, scopeName)` |
| `AssemblyRef` | Type in different assembly | `new AssemblyRefUser(name, version, pkt, culture)` |

**Sources:** [src/DotNet/Importer.cs:381-399](), [src/DotNet/Importer.cs:534]()

---

## Type Resolution Optimization

### TryToUseDefs Optimization

When `ImporterOptions.TryToUseDefs` is enabled, the importer attempts to use definitions instead of references:

```mermaid
graph TB
    ImportType["Import type/method/field"]
    
    InSameModule{"Is source in<br/>target module?"}
    
    ImportType --> InSameModule
    
    InSameModule -->|No| CreateRef["Create TypeRef/MemberRef"]
    InSameModule -->|Yes| TryUseDef
    
    TryUseDef{"TryToUseDefs<br/>enabled?"}
    
    TryUseDef -->|No| CreateRef
    TryUseDef -->|Yes| ResolveToken
    
    ResolveToken["module.ResolveToken(token)"]
    
    Resolved{"Token resolved<br/>to Def?"}
    
    ResolveToken --> Resolved
    
    Resolved -->|Yes| UseDef["Return TypeDef/MethodDef/FieldDef"]
    Resolved -->|No| CreateRef
    
    CreateRef --> UpdateRowId["module.UpdateRowId(ref)"]
```

**Benefits:**
- Avoids creating unnecessary references
- Improves metadata compactness
- Enables direct access to definitions

**Caveats:**
- Only works for types in the same module
- Generic instantiations always use references
- Obfuscated code may have duplicate names

**Sources:** [src/DotNet/Importer.cs:264-273](), [src/DotNet/Importer.cs:275-306](), [src/DotNet/Importer.cs:368-369]()

---

## Common Import Patterns

### Pattern 1: Importing System.Reflection Types

```
// Basic type import
var importer = new Importer(targetModule);
var consoleRef = importer.Import(typeof(System.Console));
var writeLineMethod = importer.Import(typeof(System.Console).GetMethod("WriteLine", new[] { typeof(string) }));

// Use in instruction
instr.Operand = writeLineMethod;
```

**Sources:** [README.md:440-449]()

### Pattern 2: Importing with Options

```
// Enable all optimizations
var options = ImporterOptions.TryToUseDefs | ImporterOptions.TryToUseExistingAssemblyRefs;
var importer = new Importer(targetModule, options);

// Import will prefer TypeDef over TypeRef if in same module
var typeRef = importer.Import(someType);
```

**Sources:** [src/DotNet/Importer.cs:139-142]()

### Pattern 3: Importing from Another Module

```
var sourceModule = ModuleDefMD.Load("Other.dll");
var sourceType = sourceModule.Types.First(t => t.Name == "MyClass");

var importer = new Importer(targetModule);
var importedTypeRef = importer.Import(sourceType);
// Creates TypeRef in targetModule pointing to MyClass in Other.dll
```

**Sources:** [src/DotNet/Importer.cs:707-728]()

---

## Integration with Other Systems

### Relationship to SigComparer

```mermaid
graph TB
    Importer["Importer"]
    SigComparer["SigComparer"]
    
    ImportedRef["Imported Reference<br/>(TypeRef/MemberRef)"]
    
    Importer --> ImportedRef
    
    Compare["Compare imported ref<br/>with existing types"]
    
    ImportedRef --> Compare
    SigComparer --> Compare
    
    FindDuplicate["Avoid duplicate imports"]
    
    Compare --> FindDuplicate
```

While the `Importer` creates references, `SigComparer` can be used to check if an equivalent reference already exists, avoiding duplicates.

**Sources:** [src/DotNet/SigComparer.cs:1-100]()

### Relationship to AssemblyResolver

```mermaid
graph TB
    Importer["Importer"]
    
    CreateRef["Create TypeRef"]
    CreateAsmRef["Create AssemblyRef"]
    
    Importer --> CreateRef
    CreateRef --> CreateAsmRef
    
    TargetModule["Target Module"]
    
    CreateAsmRef --> TargetModule
    
    Resolver["AssemblyResolver"]
    ResolveRef["TypeRef.Resolve()"]
    
    TargetModule --> ResolveRef
    ResolveRef --> Resolver
    
    LoadAsm["Load assembly from disk/GAC"]
    
    Resolver --> LoadAsm
    
    TypeDef["Resolved TypeDef"]
    
    LoadAsm --> TypeDef
```

After import, the created references can be resolved using the `AssemblyResolver` to find the actual definitions.

**Sources:** [src/DotNet/Importer.cs:381-399]()

---

## Internal Implementation Details

### Recursion Protection

The `Importer` uses a `RecursionCounter` to prevent infinite recursion when importing complex types:

```mermaid
graph TB
    Import["Import operation"]
    
    Increment["recursionCounter.Increment()"]
    
    Import --> Increment
    
    LimitCheck{"Counter exceeded<br/>limit?"}
    
    Increment --> LimitCheck
    
    LimitCheck -->|Yes| ReturnNull["return null"]
    LimitCheck -->|No| Process["Process import"]
    
    Process --> Decrement["recursionCounter.Decrement()"]
    
    Decrement --> Return["return result"]
```

This protects against stack overflow when importing types with circular dependencies or deeply nested generic types.

**Sources:** [src/DotNet/Importer.cs:678-679](), [src/DotNet/Importer.cs:823-824]()

### FixSignature Flag

The internal `FixSignature` flag tracks when the imported signature may differ from the original:

**Scenarios:**
- Function pointers (`FnPtr`) mapped to `System.IntPtr`
- Multi-dimensional arrays with unknown bounds
- Custom modifiers with unknown order
- Unknown calling conventions

When `FixSignature` is set, it indicates the imported signature is approximate and may need manual verification.

**Sources:** [src/DotNet/Importer.cs:108-116](), [src/DotNet/Importer.cs:232-240]()

---

## Summary

The `Importer` class provides essential functionality for:

1. **Converting `System.Reflection` types** to dnlib references
2. **Importing types from other modules** while maintaining assembly boundaries
3. **Creating compact metadata** by reusing existing references when possible
4. **Handling generic types** and method instantiations correctly
5. **Supporting customization** through `ImportMapper` for renamed entities

The importer is crucial for code generation scenarios where you need to reference external types, methods, and fields within a newly created or modified assembly.

**Key Classes:**
- `Importer` - Main importing functionality [src/DotNet/Importer.cs:96-1040]()
- `ImporterOptions` - Configuration flags [src/DotNet/Importer.cs:12-49]()
- `ImportMapper` - Custom mapping support [src/DotNet/Importer.cs:54-90]()

---

# Page: Writing Assemblies

# Writing Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/Writer/MDTable.cs](src/DotNet/Writer/MDTable.cs)
- [src/DotNet/Writer/MDTableWriter.cs](src/DotNet/Writer/MDTableWriter.cs)
- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



This page provides an overview of dnlib's assembly writing capabilities, covering how to create, modify, and save .NET assemblies as PE files. For details on the internal architecture of the module writer, see [Module Writer Architecture](#7.1). For metadata serialization details, see [Metadata Serialization](#7.2). For PE file structure generation, see [PE File Generation](#7.3). For PDB file creation, see [PDB File Writing](#7.4).

## Purpose and Scope

The assembly writing system in dnlib takes in-memory metadata representations (from the [Type and Member Definitions](#4) system) and generates valid .NET PE files. This involves:

- Serializing metadata tables and heaps
- Generating PE file structures (headers, sections, data directories)
- Writing method bodies and field data
- Creating strong name signatures
- Generating PDB debug files
- Calculating PE checksums

The writing system supports both creating new PE files from scratch and modifying existing mixed-mode (C++/CLI) assemblies while preserving native code.

---

## Writer Types

dnlib provides two module writer classes that serve different purposes:

### ModuleWriter vs NativeModuleWriter

```mermaid
graph TB
    subgraph "Writer Class Hierarchy"
        ModuleWriterBase["ModuleWriterBase<br/>(abstract base)"]
        ModuleWriter["ModuleWriter<br/>Standard writer"]
        NativeModuleWriter["NativeModuleWriter<br/>Mixed-mode writer"]
        
        ModuleWriterBase --> ModuleWriter
        ModuleWriterBase --> NativeModuleWriter
    end
    
    subgraph "Use Cases"
        NewPE["Creating new PE files<br/>Pure managed assemblies"]
        MixedMode["Modifying mixed-mode<br/>C++/CLI assemblies"]
    end
    
    subgraph "Options"
        MWO["ModuleWriterOptions"]
        NMWO["NativeModuleWriterOptions<br/>+ KeepExtraPEData<br/>+ KeepWin32Resources<br/>+ OptimizeImageSize"]
        
        MWO --> ModuleWriter
        NMWO --> NativeModuleWriter
    end
    
    ModuleWriter --> NewPE
    NativeModuleWriter --> MixedMode
    
    subgraph "Key Differences"
        MW_Creates["Creates all PE structures<br/>from scratch"]
        NMW_Reuses["Reuses original PE image<br/>Preserves native code"]
        
        ModuleWriter -.-> MW_Creates
        NativeModuleWriter -.-> NMW_Reuses
    end
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:539-710](), [src/DotNet/Writer/ModuleWriter.cs:24-144](), [src/DotNet/Writer/NativeModuleWriter.cs:59-189]()

| Writer Class | Purpose | When to Use |
|--------------|---------|-------------|
| `ModuleWriter` | Standard PE file writer | Creating new assemblies or heavily modifying pure managed assemblies |
| `NativeModuleWriter` | Mixed-mode assembly writer | Modifying C++/CLI or other assemblies with native code that must be preserved |

**ModuleWriter** creates an entirely new PE file structure. It generates all sections (`.text`, `.rsrc`, `.reloc`, `.sdata`) from scratch based on the metadata content.

**NativeModuleWriter** reuses the original PE image structure. It reads the original sections, identifies where metadata and .NET resources are located, and attempts to write the new metadata in the old location to minimize file size changes. This is essential for mixed-mode assemblies where native code references must remain valid.

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:22-24](), [src/DotNet/Writer/NativeModuleWriter.cs:55-58]()

---

## Writer Options

Both writers are configured through options classes that control PE header generation, metadata serialization, strong name signing, and PDB creation.

### Options Class Structure

```mermaid
graph LR
    subgraph "Options Hierarchy"
        MWOB["ModuleWriterOptionsBase<br/>(base class)"]
        MWO["ModuleWriterOptions"]
        NMWO["NativeModuleWriterOptions"]
        
        MWOB --> MWO
        MWOB --> NMWO
    end
    
    subgraph "Nested Options"
        PEHeadersOptions["PEHeadersOptions<br/>Machine, TimeDateStamp<br/>Characteristics, Subsystem"]
        Cor20HeaderOptions["Cor20HeaderOptions<br/>Flags, MajorRuntimeVersion<br/>EntryPoint"]
        MetadataOptions["MetadataOptions<br/>Flags, TablesHeapOptions<br/>MetadataHeaderOptions"]
    end
    
    MWOB --> PEHeadersOptions
    MWOB --> Cor20HeaderOptions
    MWOB --> MetadataOptions
    
    subgraph "Strong Name Options"
        StrongNameKey["StrongNameKey<br/>Private key for signing"]
        StrongNamePublicKey["StrongNamePublicKey<br/>Public key override"]
        DelaySign["DelaySign<br/>bool property"]
    end
    
    MWOB --> StrongNameKey
    MWOB --> StrongNamePublicKey
    MWOB --> DelaySign
    
    subgraph "PDB Options"
        WritePdb["WritePdb<br/>bool property"]
        PdbOptions["PdbWriterOptions<br/>Deterministic, PdbChecksum"]
        PdbFileName["PdbFileName<br/>string property"]
    end
    
    MWOB --> WritePdb
    MWOB --> PdbOptions
    MWOB --> PdbFileName
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:145-534](), [src/DotNet/Writer/PEHeaders.cs:12-166]()

### Key Configuration Properties

| Property | Type | Purpose |
|----------|------|---------|
| `PEHeadersOptions` | `PEHeadersOptions` | Configures PE headers (machine type, characteristics, subsystem) |
| `Cor20HeaderOptions` | `Cor20HeaderOptions` | Configures .NET metadata header (runtime version, flags) |
| `MetadataOptions` | `MetadataOptions` | Controls metadata serialization (preserve RIDs, heap offsets) |
| `StrongNameKey` | `StrongNameKey` | Private key for strong name signing |
| `DelaySign` | `bool` | Enable delay signing with public key only |
| `WritePdb` | `bool` | Generate a PDB file |
| `PdbOptions` | `PdbWriterOptions` | PDB generation options (deterministic, checksum) |
| `ShareMethodBodies` | `bool` | Allow multiple methods to share identical method body RVAs |
| `AddCheckSum` | `bool` | Calculate and write PE checksum |

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:192-353]()

### Common Configuration Patterns

The options classes provide initialization methods for common scenarios:

```
// Strong name signing (from ModuleWriterOptionsBase)
void InitializeStrongNameSigning(ModuleDef module, StrongNameKey signatureKey)

// Enhanced strong name signing without key migration
void InitializeEnhancedStrongNameSigning(ModuleDef module, 
    StrongNameKey signatureKey, StrongNamePublicKey signaturePubKey)

// Enhanced strong name signing with key migration
void InitializeEnhancedStrongNameSigning(ModuleDef module,
    StrongNameKey signatureKey, StrongNamePublicKey signaturePubKey,
    StrongNameKey identityKey, StrongNamePublicKey identityPubKey)
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:492-533]()

---

## Writing Process Overview

The module writing process follows a multi-phase pipeline. Understanding this pipeline is essential for using the writer events effectively.

### The 8-Phase Writing Pipeline

```mermaid
graph TD
    Start["Write(Stream/fileName)"] --> Phase1["Phase 1: Initialize<br/>CreateSections, CreateChunks<br/>AddChunksToSections"]
    
    Phase1 --> Event1["Event: PESectionsCreated"]
    Event1 --> Event2["Event: ChunksCreated"]
    Event2 --> Event3["Event: ChunksAddedToSections"]
    
    Event3 --> Phase2["Phase 2: Create Tables<br/>metadata.CreateTables()"]
    
    Phase2 --> Event4["Event: BeginWritePdb"]
    Event4 --> Phase3["Phase 3: Write PDB<br/>WritePdbFile()"]
    Phase3 --> Event5["Event: EndWritePdb"]
    
    Event5 --> Event6["Event: BeginCalculateRvasAndFileOffsets"]
    Event6 --> Phase4["Phase 4: Calculate Offsets<br/>CalculateRvasAndFileOffsets()"]
    Phase4 --> Event7["Event: EndCalculateRvasAndFileOffsets"]
    
    Event7 --> Event8["Event: BeginWriteChunks"]
    Event8 --> Phase5["Phase 5: Write Chunks<br/>WriteChunks()"]
    Phase5 --> Event9["Event: EndWriteChunks"]
    
    Event9 --> Event10["Event: BeginStrongNameSign"]
    Event10 --> Phase6["Phase 6: Strong Name Sign<br/>StrongNameSign()"]
    Phase6 --> Event11["Event: EndStrongNameSign"]
    
    Event11 --> Event12["Event: BeginWritePEChecksum"]
    Event12 --> Phase7["Phase 7: PE Checksum<br/>WriteCheckSum()"]
    Phase7 --> Event13["Event: EndWritePEChecksum"]
    
    Event13 --> Phase8["Phase 8: Finalize<br/>Set stream position"]
    Phase8 --> End["Return image length"]
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:689-705](), [src/DotNet/Writer/ModuleWriter.cs:231-281](), [src/DotNet/Writer/NativeModuleWriter.cs:377-503]()

### Phase Descriptions

| Phase | Purpose | Key Operations |
|-------|---------|----------------|
| **1. Initialize** | Create PE sections and chunks | Allocates sections (`.text`, `.rsrc`, etc.), creates metadata/method body chunks, initializes strong name signature |
| **2. Create Tables** | Populate metadata tables | Assigns RIDs to all types/methods/fields, creates sorted tables (InterfaceImpl, CustomAttribute, etc.) |
| **3. Write PDB** | Generate debug file | Creates Windows PDB or Portable PDB based on `PdbState` |
| **4. Calculate Offsets** | Compute RVAs and file offsets | Assigns `FileOffset` and `RVA` to all chunks, aligns sections |
| **5. Write Chunks** | Serialize all data | Writes PE headers, sections, metadata tables, method bodies, resources |
| **6. Strong Name Sign** | Apply signature | Computes and writes strong name signature if `StrongNameKey` is set |
| **7. PE Checksum** | Calculate PE checksum | Computes optional PE checksum if `AddCheckSum` is true |
| **8. Finalize** | Complete writing | Sets final stream position, returns total image length |

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:146-281]()

---

## Usage Patterns

### Basic Writing Example Structure

The typical pattern for writing an assembly involves:

1. Create or load a `ModuleDef` instance
2. Instantiate a writer (`ModuleWriter` or `NativeModuleWriter`)
3. Configure options
4. Call `Write()` method

**Referenced Code Pattern:**
- Writer instantiation: [src/DotNet/Writer/ModuleWriter.cs:131-143]()
- Options configuration: [src/DotNet/Writer/ModuleWriter.cs:56-59]()
- Write invocation: [src/DotNet/Writer/ModuleWriterBase.cs:660-673](), [src/DotNet/Writer/ModuleWriterBase.cs:689-705]()

### Writing to Different Destinations

```mermaid
graph LR
    Writer["ModuleWriter or<br/>NativeModuleWriter"]
    
    WriteFile["Write(string fileName)"]
    WriteStream["Write(Stream dest)"]
    
    Writer --> WriteFile
    Writer --> WriteStream
    
    WriteFile --> FileStream["Creates FileStream<br/>Truncates existing file"]
    WriteStream --> CustomStream["Writes to provided stream<br/>Stream position used"]
    
    FileStream --> CleanupOnError["Deletes file on error"]
    CustomStream --> NoCleanup["Caller handles stream"]
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:660-683](), [src/DotNet/Writer/ModuleWriterBase.cs:689-705]()

The `Write(string fileName)` overload automatically creates and manages a `FileStream`, deleting the file if writing fails. The `Write(Stream dest)` overload gives full control to the caller.

---

## Events and Extensibility

The writing system provides extensibility through events that fire at specific points in the pipeline. These events allow modification of the PE file during generation.

### Writer Events

```mermaid
graph TB
    subgraph "Event Subscription"
        Options["ModuleWriterOptions"]
        WriterEvent["WriterEvent<br/>event EventHandler2<ModuleWriterEventArgs>"]
        Options --> WriterEvent
    end
    
    subgraph "Event Types (ModuleWriterEvent enum)"
        Begin["Begin - Writing starts"]
        PESectionsCreated["PESectionsCreated - Sections created"]
        ChunksCreated["ChunksCreated - Chunks allocated"]
        ChunksAddedToSections["ChunksAddedToSections - Layout done"]
        BeginWritePdb["BeginWritePdb - Before PDB write"]
        EndWritePdb["EndWritePdb - After PDB write"]
        BeginCalculateRvasAndFileOffsets["BeginCalculateRvasAndFileOffsets"]
        EndCalculateRvasAndFileOffsets["EndCalculateRvasAndFileOffsets"]
        BeginWriteChunks["BeginWriteChunks - Before data write"]
        EndWriteChunks["EndWriteChunks - After data write"]
        BeginStrongNameSign["BeginStrongNameSign"]
        EndStrongNameSign["EndStrongNameSign"]
        BeginWritePEChecksum["BeginWritePEChecksum"]
        EndWritePEChecksum["EndWritePEChecksum"]
        End["End - Writing complete"]
    end
    
    WriterEvent --> Begin
    WriterEvent --> PESectionsCreated
    WriterEvent --> ChunksCreated
    WriterEvent --> ChunksAddedToSections
    WriterEvent --> BeginWritePdb
    WriterEvent --> EndWritePdb
    WriterEvent --> BeginCalculateRvasAndFileOffsets
    WriterEvent --> EndCalculateRvasAndFileOffsets
    WriterEvent --> BeginWriteChunks
    WriterEvent --> EndWriteChunks
    WriterEvent --> BeginStrongNameSign
    WriterEvent --> EndStrongNameSign
    WriterEvent --> BeginWritePEChecksum
    WriterEvent --> EndWritePEChecksum
    WriterEvent --> End
    
    subgraph "Event Args"
        EventArgs["ModuleWriterEventArgs<br/>- Writer (ModuleWriterBase)<br/>- Event (ModuleWriterEvent)"]
    end
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:21-41](), [src/DotNet/Writer/ModuleWriterBase.cs:163-164]()

### Practical Event Usage

Events enable advanced scenarios such as:

- **ChunksCreated**: Add custom chunks to sections before offset calculation
- **BeginCalculateRvasAndFileOffsets**: Modify chunk layout or add sections
- **BeginWriteChunks**: Perform final modifications to chunk data
- **BeginStrongNameSign**: Hook into the signing process

Event handlers receive a `ModuleWriterEventArgs` containing:
- `Writer`: The `ModuleWriterBase` instance (cast to `ModuleWriter` or `NativeModuleWriter`)
- `Event`: The specific `ModuleWriterEvent` enum value

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:21-41]()

### Progress Reporting

In addition to phase events, the writer provides progress updates:

```
// From ModuleWriterOptionsBase
event EventHandler2<ModuleWriterProgressEventArgs> ProgressUpdated

// ModuleWriterProgressEventArgs contains:
// - Writer: ModuleWriterBase
// - Progress: double (0.0 - 1.0)
```

Progress events fire during metadata creation, which is the longest phase for large assemblies.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:44-68](), [src/DotNet/Writer/ModuleWriterBase.cs:169-170]()

---

## Common Scenarios

### Strong Name Signing

Strong name signing requires configuring the `StrongNameKey` property. The writer automatically:

1. Creates a `StrongNameSignature` chunk with appropriate size
2. Adds the signature to the `.text` section
3. Signs the assembly during Phase 6
4. Sets the `StrongNameSigned` flag in the COR20 header

For delay signing, set `DelaySign = true` and provide only the public key in `StrongNamePublicKey`. The signature space is reserved but not populated.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:723-736](), [src/DotNet/Writer/ModuleWriterBase.cs:832-835]()

### Metadata RID Preservation

When modifying an existing assembly (especially with `NativeModuleWriter`), preserving metadata RIDs may be essential. Configure this through `MetadataOptions.Flags`:

```
// Preserve all RIDs
options.MetadataOptions.Flags |= MetadataFlags.PreserveRids;

// Preserve specific table RIDs
options.MetadataOptions.Flags |= MetadataFlags.PreserveTypeDefRids;
options.MetadataOptions.Flags |= MetadataFlags.PreserveMethodRids;
```

This prevents reordering of metadata tables, ensuring tokens remain stable. This is critical for C++/CLI assemblies where native code references managed methods by token.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:39-51]()

### PE Checksum Calculation

To add a valid PE checksum (required for kernel-mode drivers), set:

```
options.AddCheckSum = true;
```

The checksum is calculated during Phase 7 using [src/PE/PEExtensions.cs:18-46](). The writer reads the entire PE file and computes a checksum, then writes it to the optional header.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:281](), [src/PE/PEExtensions.cs:18-29]()

### Win32 Resources

Win32 resources are handled through the `Win32Resources` property. If not set, the writer uses the module's existing resources. To exclude all resources:

```
options.NoWin32Resources = true;
```

Custom resources can be provided by setting the `Win32Resources` property to a `Win32Resources` instance.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:216-230](), [src/DotNet/Writer/ModuleWriter.cs:164-168]()

### Native Module Optimization

`NativeModuleWriter` has a special `OptimizeImageSize` mode that attempts to reuse the old PE layout:

- Method bodies are written to their original RVAs if they still fit
- Metadata is written to the old metadata location if the new metadata fits
- Win32 resources reuse their old location if unchanged
- Debug directory reuses its old location

This minimizes file size changes, which can be important for signed or protected binaries.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:34-51](), [src/DotNet/Writer/NativeModuleWriter.cs:387-419]()

---

## Writer Accessibility Points

### Public Properties on Writers

Both `ModuleWriter` and `NativeModuleWriter` expose various properties for inspection during writing:

| Property | Type | Description |
|----------|------|-------------|
| `Module` | `ModuleDef` | The module being written |
| `TheOptions` | `ModuleWriterOptionsBase` | The options instance |
| `Sections` | `List<PESection>` | All PE sections |
| `TextSection` | `PESection` | The `.text` section |
| `RsrcSection` | `PESection` | The `.rsrc` section (or null) |
| `Constants` | `UniqueChunkList<ByteArrayChunk>` | Field initial values |
| `MethodBodies` | `MethodBodyChunks` | Method body chunks |
| `NetResources` | `NetResources` | .NET resources |
| `Metadata` | `Metadata` | Metadata writer |
| `Win32Resources` | `Win32ResourcesChunk` | Win32 resources (or null) |
| `StrongNameSignature` | `StrongNameSignature` | Strong name signature (or null) |
| `DebugDirectory` | `DebugDirectory` | Debug directory (or null) |

These properties are accessible during event handlers, allowing inspection and modification of the writing process.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:587-644](), [src/DotNet/Writer/ModuleWriter.cs:64-125]()

### Adding Custom Sections

Custom PE sections can be added using the `AddSection()` method:

```
// From event handler or before writing
writer.AddSection(customPESection);
```

The method ensures the relocation section (`.reloc`) remains last, as required by the PE format.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:627-628](), [src/DotNet/Writer/ModuleWriter.cs:70-75]()

---

## Error Handling and Logging

The writing system uses the `ILogger` interface for error reporting. Set the logger on options:

```
options.Logger = customLogger;           // General logger
options.MetadataLogger = metadataLogger; // Metadata-specific logger
```

If no logger is set and an error occurs, a `ModuleWriterException` is thrown. To suppress exceptions, use `DummyLogger.NoThrowInstance`.

The logger receives messages at various verbosity levels during the writing process, useful for debugging metadata issues or tracking down serialization problems.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:177-189]()

---

# Page: Module Writer Architecture

# Module Writer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



## Purpose and Scope

This page documents the architecture of dnlib's module writing system, which transforms in-memory `ModuleDef` instances into PE files on disk. It covers the writer class hierarchy, configuration options, event system, and the multi-phase writing pipeline. For detailed information on metadata table serialization, see [Metadata Serialization](#7.2). For PE file structure and section generation, see [PE File Generation](#7.3). For PDB debugging file creation, see [PDB File Writing](#7.4).

---

## Writer Class Hierarchy

The module writer system is built around an abstract base class with two concrete implementations for different assembly types.

### Class Structure

```mermaid
graph TB
    ModuleWriterBase["ModuleWriterBase<br/>(abstract base)"]
    ModuleWriter["ModuleWriter<br/>(standard assemblies)"]
    NativeModuleWriter["NativeModuleWriter<br/>(C++/CLI assemblies)"]
    
    ModuleWriterBase --> ModuleWriter
    ModuleWriterBase --> NativeModuleWriter
    
    ModuleWriterOptionsBase["ModuleWriterOptionsBase<br/>(base options)"]
    ModuleWriterOptions["ModuleWriterOptions"]
    NativeModuleWriterOptions["NativeModuleWriterOptions"]
    
    ModuleWriterOptionsBase --> ModuleWriterOptions
    ModuleWriterOptionsBase --> NativeModuleWriterOptions
    
    ModuleWriter -.uses.-> ModuleWriterOptions
    NativeModuleWriter -.uses.-> NativeModuleWriterOptions
```

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:539-710](), [src/DotNet/Writer/ModuleWriter.cs:24-48](), [src/DotNet/Writer/NativeModuleWriter.cs:59-189]()

### ModuleWriterBase

`ModuleWriterBase` is the abstract base class that defines the common infrastructure for all module writers. It manages shared resources and defines the high-level writing workflow.

**Key Properties:**
- `DestinationStream` - output stream for the PE file
- `Constants` - unique byte array constants (field initial values)
- `MethodBodies` - CIL method body chunks
- `NetResources` - .NET embedded resources
- `Metadata` - metadata tables and heaps
- `Win32Resources` - Win32 resource directory
- `StrongNameSignature` - strong name signature placeholder
- `DebugDirectory` - debug directory entries

**Key Methods:**
- `Write(string fileName)` - writes module to file
- `Write(Stream dest)` - writes module to stream
- `WriteImpl()` - abstract method implementing the actual write logic

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:539-645]()

### ModuleWriter

`ModuleWriter` creates PE files from scratch for standard managed assemblies. It generates all PE sections (.text, .sdata, .rsrc, .reloc) and populates them with new data.

**Key Properties:**
- `Sections` - list of PE sections to write
- `TextSection` - .text section containing code and metadata
- `SdataSection` - .sdata section for managed exports (if any)
- `RsrcSection` - .rsrc section for Win32 resources
- `RelocSection` - .reloc section for base relocations
- `PEHeaders` - DOS and PE headers
- `ImageCor20Header` - COR20 (.NET) header

Sources: [src/DotNet/Writer/ModuleWriter.cs:24-96]()

### NativeModuleWriter

`NativeModuleWriter` is designed for mixed-mode assemblies (C++/CLI) that contain both managed and native code. It reuses the original PE file structure to preserve native code while updating managed metadata.

**Key Features:**
- Preserves original PE sections and native code
- Can reuse old method body locations (optimization)
- Keeps extra PE data at end of file (optional)
- Handles VTable fixups for managed exports

**Key Properties:**
- `OptimizeImageSize` - enables reusing old MD locations
- `KeepExtraPEData` - preserves data after PE file
- `KeepWin32Resources` - preserves original Win32 resources
- `OrigSections` - list of original PE section data

Sources: [src/DotNet/Writer/NativeModuleWriter.cs:59-189]()

---

## Writer Options

### ModuleWriterOptionsBase

The base options class defines common configuration for both writer types.

```mermaid
graph LR
    ModuleWriterOptionsBase["ModuleWriterOptionsBase"]
    
    PEHeadersOptions["PEHeadersOptions<br/>Machine, TimeDateStamp<br/>ImageBase, Subsystem"]
    Cor20HeaderOptions["Cor20HeaderOptions<br/>Flags, EntryPoint<br/>MajorRuntimeVersion"]
    MetadataOptions["MetadataOptions<br/>Flags, CustomHeaps<br/>PreserveRids"]
    
    StrongNameKey["StrongNameKey<br/>Key pair for signing"]
    PdbOptions["PDB Options<br/>WritePdb, PdbFileName<br/>PdbStream"]
    
    ModuleWriterOptionsBase --> PEHeadersOptions
    ModuleWriterOptionsBase --> Cor20HeaderOptions
    ModuleWriterOptionsBase --> MetadataOptions
    ModuleWriterOptionsBase --> StrongNameKey
    ModuleWriterOptionsBase --> PdbOptions
```

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:147-437]()

**Important Properties:**

| Property | Type | Description |
|----------|------|-------------|
| `PEHeadersOptions` | `PEHeadersOptions` | PE file header configuration (Machine, ImageBase, etc.) |
| `Cor20HeaderOptions` | `Cor20HeaderOptions` | COR20 header configuration (flags, entry point) |
| `MetadataOptions` | `MetadataOptions` | Metadata generation options (preserve RIDs, heap options) |
| `StrongNameKey` | `StrongNameKey` | Strong name key pair for signing |
| `StrongNamePublicKey` | `StrongNamePublicKey` | Public key override (for enhanced strong naming) |
| `DelaySign` | `bool` | Enable delay signing |
| `ShareMethodBodies` | `bool` | Allow multiple methods to share same RVA (default: true) |
| `AddCheckSum` | `bool` | Calculate and write PE checksum |
| `WritePdb` | `bool` | Generate PDB file |
| `PdbOptions` | `PdbWriterOptions` | PDB generation options |
| `ModuleKind` | `ModuleKind` | EXE vs DLL classification |

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:147-353]()

### Strong Name Signing Configuration

The options class provides helper methods for configuring strong name signing:

- `InitializeStrongNameSigning(ModuleDef, StrongNameKey)` - standard strong name signing
- `InitializeEnhancedStrongNameSigning(...)` - enhanced strong name signing without key migration
- `InitializeEnhancedStrongNameSigning(...)` - enhanced strong name signing with key migration

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:492-533]()

### ModuleWriterOptions

Simple derived class used by `ModuleWriter` with no additional properties.

Sources: [src/DotNet/Writer/ModuleWriter.cs:13-19]()

### NativeModuleWriterOptions

Extends the base options with properties specific to native module writing:

| Property | Type | Description |
|----------|------|-------------|
| `KeepExtraPEData` | `bool` | Preserve extra data after PE file end |
| `KeepWin32Resources` | `bool` | Keep original Win32 resources |
| `OptimizeImageSize` | `bool` | Try to reuse old metadata locations |

The constructor automatically sets `MetadataFlags.PreserveAllMethodRids` because C++/CLI assemblies may call `Module.ResolveMethod()` at runtime.

Sources: [src/DotNet/Writer/NativeModuleWriter.cs:15-52]()

---

## Event System

### ModuleWriterEvent Enumeration

The `ModuleWriterEvent` enum defines checkpoints in the writing process where events are raised:

```mermaid
graph TB
    Begin["Begin"]
    PESectionsCreated["PESectionsCreated"]
    ChunksCreated["ChunksCreated"]
    ChunksAddedToSections["ChunksAddedToSections"]
    BeginWritePdb["BeginWritePdb"]
    EndWritePdb["EndWritePdb"]
    BeginCalculateRvas["BeginCalculateRvasAndFileOffsets"]
    EndCalculateRvas["EndCalculateRvasAndFileOffsets"]
    BeginWriteChunks["BeginWriteChunks"]
    EndWriteChunks["EndWriteChunks"]
    BeginStrongNameSign["BeginStrongNameSign"]
    EndStrongNameSign["EndStrongNameSign"]
    BeginWritePEChecksum["BeginWritePEChecksum"]
    EndWritePEChecksum["EndWritePEChecksum"]
    End["End"]
    
    Begin --> PESectionsCreated
    PESectionsCreated --> ChunksCreated
    ChunksCreated --> ChunksAddedToSections
    ChunksAddedToSections --> BeginWritePdb
    BeginWritePdb --> EndWritePdb
    EndWritePdb --> BeginCalculateRvas
    BeginCalculateRvas --> EndCalculateRvas
    EndCalculateRvas --> BeginWriteChunks
    BeginWriteChunks --> EndWriteChunks
    EndWriteChunks --> BeginStrongNameSign
    BeginStrongNameSign --> EndStrongNameSign
    EndStrongNameSign --> BeginWritePEChecksum
    BeginWritePEChecksum --> EndWritePEChecksum
    EndWritePEChecksum --> End
```

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:163-170](), [src/DotNet/Writer/ModuleWriter.cs:146-280]()

### Event Handlers

**WriterEvent:**
```csharp
public event EventHandler2<ModuleWriterEventArgs> WriterEvent;
```

Raised at various times during writing. Event listeners can modify the file, add extra metadata, encrypt methods, etc.

**ProgressUpdated:**
```csharp
public event EventHandler2<ModuleWriterProgressEventArgs> ProgressUpdated;
```

Raised when progress is updated during metadata creation and writing. The `Progress` property ranges from 0.0 to 1.0.

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:163-170]()

---

## The Multi-Phase Writing Pipeline

### Overall Pipeline Diagram

```mermaid
graph TB
    subgraph "Phase 1: Initialize"
        CreateSections["CreateSections()<br/>Create PE section objects"]
        CreateChunks["CreateChunks()<br/>Create chunk objects"]
        AddChunksToSections["AddChunksToSections()<br/>Assign chunks to sections"]
    end
    
    subgraph "Phase 2: Metadata Creation"
        CreateTables["metadata.CreateTables()<br/>Populate all MD tables<br/>Build heaps"]
    end
    
    subgraph "Phase 3: Pre-Write"
        WritePdb["WritePdbFile()<br/>Generate PDB file"]
        OnBeforeSetOffset["metadata.OnBeforeSetOffset()<br/>Finalize metadata"]
    end
    
    subgraph "Phase 4: Layout"
        CalcRvas["CalculateRvasAndFileOffsets()<br/>Compute addresses"]
        InitChunkProps["InitializeChunkProperties()<br/>Set cross-references"]
    end
    
    subgraph "Phase 5: Write"
        WriteChunks["WriteChunks()<br/>Write all data"]
    end
    
    subgraph "Phase 6: Sign"
        StrongNameSign["StrongNameSign()<br/>Apply signature"]
    end
    
    subgraph "Phase 7: Finalize"
        WriteChecksum["WriteCheckSum()<br/>Calculate PE checksum"]
    end
    
    CreateSections --> CreateChunks
    CreateChunks --> AddChunksToSections
    AddChunksToSections --> CreateTables
    CreateTables --> WritePdb
    WritePdb --> OnBeforeSetOffset
    OnBeforeSetOffset --> CalcRvas
    CalcRvas --> InitChunkProps
    InitChunkProps --> WriteChunks
    WriteChunks --> StrongNameSign
    StrongNameSign --> WriteChecksum
```

Sources: [src/DotNet/Writer/ModuleWriter.cs:146-281](), [src/DotNet/Writer/NativeModuleWriter.cs:204-503]()

### Phase 1: Initialization

The initialization phase creates the basic structure without populating content.

**ModuleWriter initialization:**
1. `CreateSections()` - creates section objects (.text, .sdata, .rsrc, .reloc, optionally .mvid)
2. `CreateChunks()` - creates chunk objects (PEHeaders, ImportAddressTable, ImageCor20Header, metadata, etc.)
3. `AddChunksToSections()` - assigns chunks to appropriate sections with alignment

**NativeModuleWriter initialization:**
1. `CreatePESections()` - creates new sections (.text, .rsrc)
2. `CreateRawSections()` - reads original PE section data into `OrigSection` objects
3. `CreateExtraData()` - preserves any data after the PE file (if `KeepExtraPEData` is true)
4. `CreateChunks()` - creates metadata and other chunks
5. `AddChunksToSections()` - assigns chunks to sections

Sources: [src/DotNet/Writer/ModuleWriter.cs:152-229](), [src/DotNet/Writer/NativeModuleWriter.cs:215-252]()

### Phase 2: Metadata Creation

The `metadata.CreateTables()` call triggers the serialization of all in-memory metadata into tables and heaps. This is the most complex phase and is detailed in [Metadata Serialization](#7.2).

High-level steps:
1. Allocate RIDs (row IDs) for all metadata tables
2. Populate metadata table rows
3. Build heaps (#Strings, #GUID, #Blob, #US)
4. Sort tables that require sorting
5. Create portable PDB metadata (if applicable)

Sources: [src/DotNet/Writer/ModuleWriter.cs:148](), [src/DotNet/Writer/NativeModuleWriter.cs:211]()

### Phase 3: PDB and Finalization

Before calculating offsets, the PDB file is written (if `WritePdb` is true) because it needs to be hashed for debug directory entries.

**PDB Writing:**
- `WritePdbFile()` generates Windows PDB, Portable PDB, or Embedded Portable PDB
- Creates `DebugDirectory` entries with PDB GUID, timestamp, and path
- Optionally adds reproducible debug directory entry
- Optionally adds PDB checksum entry

**Metadata Finalization:**
- `metadata.OnBeforeSetOffset()` performs final preparation before offset calculation
- Resolves any pending references
- Finalizes heap contents

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:851-939](), [src/DotNet/Writer/ModuleWriter.cs:236-241]()

### Phase 4: RVA and Offset Calculation

This phase computes the file offset and RVA (Relative Virtual Address) for every chunk.

**ModuleWriter:**
- Removes empty sections
- Builds chunk list: PEHeaders + all sections
- Calls `CalculateRvasAndFileOffsets()` with file alignment and section alignment
- Each chunk's `SetOffset()` method is called with its calculated position

**NativeModuleWriter:**
- Attempts to reuse old metadata locations if `OptimizeImageSize` is true
- Calls `ReuseIfPossible()` for metadata, Win32 resources, COR20 header, strong name signature
- Handles method body reuse if all method bodies can be reused
- Creates header section from original PE
- Builds chunk list: header + original sections + new sections + extra data
- Calls `CalculateRvasAndFileOffsets()`
- Initializes reused chunks with their original RVAs

Sources: [src/DotNet/Writer/ModuleWriter.cs:242-263](), [src/DotNet/Writer/NativeModuleWriter.cs:385-466]()

### Phase 5: Writing Chunks

All chunks are written to the destination stream in order.

**Chunk Writing:**
```mermaid
graph LR
    Writer["DataWriter"]
    PEHeaders["PEHeaders"]
    Section1["Section 1"]
    Section2["Section 2"]
    SectionN["Section N"]
    Padding["File Alignment<br/>Padding"]
    
    Writer --> PEHeaders
    PEHeaders --> Padding
    Padding --> Section1
    Section1 --> Padding
    Padding --> Section2
    Section2 --> Padding
    Padding --> SectionN
```

Each chunk's `WriteTo(DataWriter)` method is called. After each chunk, padding is added to maintain file alignment.

**NativeModuleWriter additional steps:**
- Original section data is written
- Reused chunks are written at their original file offsets
- Reused method bodies are written at their original locations
- PE headers are updated with new section count and sizes

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:813-826](), [src/DotNet/Writer/ModuleWriter.cs:264-268](), [src/DotNet/Writer/NativeModuleWriter.cs:468-486]()

### Phase 6: Strong Name Signing

If a strong name key is provided, the assembly is signed after writing.

**Strong Name Signing Process:**
1. The strong name signature location was reserved during chunk creation
2. After all data is written, the hash of the PE file is computed
3. The hash is signed with the strong name key
4. The signature is written to the reserved location

For delay signing, only the public key is written (the signature space is zeroed).

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:832-835](), [src/DotNet/Writer/ModuleWriter.cs:270-273]()

### Phase 7: PE Checksum Calculation

If `AddCheckSum` is true, the PE checksum is calculated and written to the optional header.

**Checksum Calculation:**
1. Stream position is reset to the beginning
2. `CalculatePECheckSum()` computes the checksum (sum of all 16-bit words)
3. Checksum is written to the optional header at the saved offset

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:461-490](), [src/DotNet/Writer/ModuleWriter.cs:275-278](), [src/PE/PEExtensions.cs:18-46]()

---

## Key Components and Chunks

### Chunk Architecture

The writer uses a chunk-based architecture where each piece of data is represented by an `IChunk` object.

```mermaid
graph TB
    IChunk["IChunk interface<br/>SetOffset, WriteTo<br/>GetFileLength, GetVirtualSize"]
    
    PEHeaders["PEHeaders"]
    ImageCor20Header["ImageCor20Header<br/>COR20 header"]
    Metadata["Metadata<br/>Tables and heaps"]
    MethodBodyChunks["MethodBodyChunks<br/>CIL method bodies"]
    NetResources["NetResources<br/>.NET resources"]
    Win32ResourcesChunk["Win32ResourcesChunk<br/>Win32 resources"]
    StrongNameSignature["StrongNameSignature<br/>Signature placeholder"]
    DebugDirectory["DebugDirectory<br/>Debug directory entries"]
    ImportAddressTable["ImportAddressTable<br/>IAT"]
    ImportDirectory["ImportDirectory<br/>Import descriptor"]
    StartupStub["StartupStub<br/>Native entry point"]
    RelocDirectory["RelocDirectory<br/>Base relocations"]
    
    IChunk --> PEHeaders
    IChunk --> ImageCor20Header
    IChunk --> Metadata
    IChunk --> MethodBodyChunks
    IChunk --> NetResources
    IChunk --> Win32ResourcesChunk
    IChunk --> StrongNameSignature
    IChunk --> DebugDirectory
    IChunk --> ImportAddressTable
    IChunk --> ImportDirectory
    IChunk --> StartupStub
    IChunk --> RelocDirectory
```

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:556-617]()

### Component Descriptions

| Component | Purpose | Default Alignment |
|-----------|---------|-------------------|
| `Constants` | Unique byte array constants (field initial values) | 8 bytes |
| `MethodBodies` | CIL method bodies with exception handlers | 4 bytes |
| `NetResources` | Embedded .NET resources | 4 bytes |
| `Metadata` | Metadata tables and heaps (#Strings, #GUID, #Blob, #US, #~) | 4 bytes |
| `Win32Resources` | Win32 resource directory tree | 8 bytes |
| `StrongNameSignature` | Strong name signature (reserved space) | 4 bytes |
| `DebugDirectory` | Debug directory entries (for PDB) | 4 bytes |
| `ImageCor20Header` | COR20 header (points to metadata, resources, etc.) | 4 bytes |

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:540-553](), [src/DotNet/Writer/ModuleWriter.cs:207-228]()

### PE Section Layout (ModuleWriter)

```mermaid
graph TB
    subgraph ".mvid section (optional)"
        MVID["Module GUID<br/>16 bytes"]
    end
    
    subgraph ".text section"
        IAT["ImportAddressTable"]
        COR20["ImageCor20Header"]
        StrongName["StrongNameSignature"]
        Constants["Constants"]
        MethodBodies["MethodBodyChunks"]
        NetRes["NetResources"]
        MD["Metadata"]
        DebugDir["DebugDirectory"]
        ImpDir["ImportDirectory"]
        Stub["StartupStub"]
    end
    
    subgraph ".sdata section"
        ExportDir["Export Directory<br/>(managed exports)"]
    end
    
    subgraph ".rsrc section"
        Win32Res["Win32ResourcesChunk"]
    end
    
    subgraph ".reloc section"
        Relocs["RelocDirectory"]
    end
    
    MVID --> IAT
    IAT --> COR20
    COR20 --> StrongName
    StrongName --> Constants
    Constants --> MethodBodies
    MethodBodies --> NetRes
    NetRes --> MD
    MD --> DebugDir
    DebugDir --> ImpDir
    ImpDir --> Stub
    Stub --> ExportDir
    ExportDir --> Win32Res
    Win32Res --> Relocs
```

Sources: [src/DotNet/Writer/ModuleWriter.cs:170-229]()

---

## ModuleWriter vs NativeModuleWriter

### Comparison Table

| Aspect | ModuleWriter | NativeModuleWriter |
|--------|--------------|-------------------|
| **Use Case** | Pure managed assemblies (C#, VB.NET) | Mixed-mode assemblies (C++/CLI) |
| **PE Structure** | Creates new PE file from scratch | Reuses original PE file structure |
| **Native Code** | Not supported | Preserved from original file |
| **Method Bodies** | Always written to new location | Can reuse original locations |
| **Metadata** | Always written to new location | Can reuse original location |
| **Sections** | Generates: .mvid, .text, .sdata, .rsrc, .reloc | Preserves original sections + adds .text, .rsrc |
| **Performance** | Fast, no need to read original | Slower, reads original PE data |
| **Size Optimization** | Always optimizes | Can optimize if `OptimizeImageSize` is true |
| **Extra Data** | Not applicable | Can preserve via `KeepExtraPEData` |
| **Token Preservation** | Optional | Required (sets `PreserveAllMethodRids`) |

### When to Use Each

**Use ModuleWriter when:**
- Creating or modifying pure managed assemblies
- No native code is present
- You want a clean, optimized PE file
- The assembly is C#, VB.NET, F#, etc.

**Use NativeModuleWriter when:**
- Working with C++/CLI mixed-mode assemblies
- Assembly contains native code (IJW - "It Just Works")
- Need to preserve VTable fixups
- Original PE structure must be maintained
- Module has `IsILOnly == false`

Sources: [src/DotNet/Writer/ModuleWriter.cs:22-23](), [src/DotNet/Writer/NativeModuleWriter.cs:56-58](), [README.md:63-80]()

### Optimization: Method Body Reuse

`NativeModuleWriter` can reuse old method body locations when `OptimizeImageSize` is true.

**Reuse Conditions:**
1. Method body size hasn't changed
2. Method body RVA is properly aligned
3. No other reused chunk overlaps this location
4. The method body chunk reports `CanReuse()` returns true

**Benefits:**
- Smaller output file (no duplicate method bodies)
- Faster writing (less data to write)
- Original method RVAs preserved (important for reflection)

**Mechanism:**
- `MethodBodyChunks.CanReuseOldBodyLocation` is set to true
- During RVA calculation, `ReuseIfPossible()` attempts to reuse each body
- Reused bodies are tracked in `reusedChunks` list
- After normal chunk writing, reused bodies are written at original offsets

Sources: [src/DotNet/Writer/NativeModuleWriter.cs:34-51](), [src/DotNet/Writer/NativeModuleWriter.cs:347-366](), [src/DotNet/Writer/NativeModuleWriter.cs:413-414]()

### Optimization: Metadata Location Reuse

`NativeModuleWriter` can attempt to write the new metadata at the same location as the old metadata.

**Reuse Conditions:**
1. `OptimizeImageSize` is true
2. New metadata size ≤ old metadata size
3. Metadata RVA is properly aligned
4. TypeDefOrRef tokens were preserved (prevents #Blob heap growth)

**Why Token Preservation Matters:**
- Type signatures in #Blob contain encoded TypeDefOrRef tokens
- If tokens change, #Blob heap grows (different encoded values)
- Larger #Blob heap may not fit in old location
- `NativeModuleWriterOptions` constructor sets `PreserveTypeRefRids | PreserveTypeDefRids | PreserveTypeSpecRids` flags

Sources: [src/DotNet/Writer/NativeModuleWriter.cs:44-51](), [src/DotNet/Writer/NativeModuleWriter.cs:387-398]()

---

## Usage Examples

### Basic Module Writing

```csharp
// Load module
var module = ModuleDefMD.Load("input.dll");

// Create options
var options = new ModuleWriterOptions(module);
options.Logger = DummyLogger.NoThrowInstance;

// Write module
module.Write("output.dll", options);
```

Sources: [README.md:57-61]()

### Writing with Strong Name Signing

```csharp
var module = ModuleDefMD.Load("input.dll");
var options = new ModuleWriterOptions(module);

// Load strong name key
var snKey = new StrongNameKey("keyfile.snk");

// Initialize signing
options.InitializeStrongNameSigning(module, snKey);

// Write and sign
module.Write("output.dll", options);
```

Sources: [README.md:116-135]()

### Writing with PDB Generation

```csharp
var module = ModuleDefMD.Load("input.dll");
var options = new ModuleWriterOptions(module);

// Enable PDB writing
options.WritePdb = true;
options.PdbFileName = "output.pdb"; // Optional, defaults to output.dll -> output.pdb

// Write PE and PDB
module.Write("output.dll", options);
```

Sources: [README.md:89-98]()

### Using NativeModuleWriter for C++/CLI

```csharp
var module = ModuleDefMD.Load("mixed.dll");

// Use NativeWrite for mixed-mode assemblies
if (!module.IsILOnly) {
    var options = new NativeModuleWriterOptions(module, optimizeImageSize: true);
    module.NativeWrite("output.dll", options);
} else {
    module.Write("output.dll");
}
```

Sources: [README.md:70-80]()

### Subscribing to Writer Events

```csharp
var module = ModuleDefMD.Load("input.dll");
var options = new ModuleWriterOptions(module);

// Subscribe to events
options.WriterEvent += (sender, e) => {
    Console.WriteLine($"Event: {e.Event}");
    
    // Modify metadata at specific points
    if (e.Event == ModuleWriterEvent.EndCalculateRvasAndFileOffsets) {
        // All RVAs are known, can encrypt methods, etc.
    }
};

options.ProgressUpdated += (sender, e) => {
    Console.WriteLine($"Progress: {e.Progress:P0}");
};

module.Write("output.dll", options);
```

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:163-170]()

---

## Error Handling and Logging

The writer uses an `ILogger` interface for reporting errors and warnings.

### Logger Configuration

```csharp
var options = new ModuleWriterOptions(module);

// Use a logger that throws on errors (default if Logger is null)
options.Logger = null;

// Use a logger that doesn't throw (logs to console/debug)
options.Logger = DummyLogger.NoThrowInstance;

// Use a custom logger
options.Logger = new MyCustomLogger();

// Separate logger for metadata (if null, uses main Logger)
options.MetadataLogger = new MyMetadataLogger();
```

**Logger Methods:**
- `Log(object sender, LoggerEvent loggerEvent, string format, params object[] args)`
- `void Error(string message)` - reports error
- `bool IgnoresEvent(LoggerEvent loggerEvent)` - checks if event should be logged

If `Logger` is `null` and an error occurs, a `ModuleWriterException` is thrown.

Sources: [src/DotNet/Writer/ModuleWriterBase.cs:177-189]()

---

This document provides an overview of the module writer architecture. For implementation details on specific subsystems:
- Metadata table generation: [Metadata Serialization](#7.2)
- PE structure and sections: [PE File Generation](#7.3)  
- Debug information: [PDB File Writing](#7.4)

---

# Page: Metadata Serialization

# Metadata Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/Writer/MDTable.cs](src/DotNet/Writer/MDTable.cs)
- [src/DotNet/Writer/MDTableWriter.cs](src/DotNet/Writer/MDTableWriter.cs)
- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



## Purpose and Scope

This document covers how dnlib serializes in-memory .NET metadata structures into binary metadata tables and heaps that are written to the PE file. This is phase 3 of the 8-phase write pipeline, where the object model is converted into ECMA-335 compliant binary metadata.

For information about the overall module writing pipeline and the 8 phases, see [Module Writer Architecture](#7.1). For PE file structure generation, see [PE File Generation](#7.3). For reading metadata, see [Metadata Tables and Streams](#3.3).

---

## Overview

The metadata serialization process transforms in-memory metadata definitions (`TypeDef`, `MethodDef`, `FieldDef`, etc.) into the binary format required by the ECMA-335 specification. This involves:

1. **RID Allocation**: Assigning unique Row IDs (RIDs) to all metadata elements
2. **Table Population**: Creating rows in 64 possible metadata tables
3. **Heap Building**: Constructing #Strings, #Blob, #GUID, and #US heaps
4. **Table Sorting**: Sorting certain tables (InterfaceImpl, Constant, CustomAttribute, etc.)
5. **Binary Writing**: Serializing tables and heaps to the output stream

The process is coordinated by the `Metadata` class and executed when `metadata.CreateTables()` is called from the module writer.

**Sources**: [src/DotNet/Writer/Metadata.cs:1-500](), [src/DotNet/Writer/ModuleWriter.cs:146-150]()

---

## Core Architecture

### The Metadata Class

The `Metadata` abstract class in [src/DotNet/Writer/Metadata.cs:442-580]() is the central coordinator for metadata serialization. It maintains references to all heaps and tracks all metadata elements that need to be serialized.

```mermaid
graph TB
    subgraph "Metadata Coordination"
        Metadata["Metadata<br/>(abstract base class)"]
        NormalMetadata["NormalMetadata<br/>(concrete implementation)"]
        
        Metadata --> NormalMetadata
    end
    
    subgraph "Metadata Heaps"
        TablesHeap["TablesHeap<br/>64 metadata tables"]
        StringsHeap["StringsHeap<br/>#Strings heap"]
        BlobHeap["BlobHeap<br/>#Blob heap"]
        GuidHeap["GuidHeap<br/>#GUID heap"]
        USHeap["USHeap<br/>#US heap"]
        PdbHeap["PdbHeap<br/>#Pdb heap (portable PDB)"]
    end
    
    subgraph "Tracked Collections"
        moduleDefInfos["moduleDefInfos<br/>Rows&lt;ModuleDef&gt;"]
        interfaceImplInfos["interfaceImplInfos<br/>SortedRows&lt;InterfaceImpl&gt;"]
        customAttributeInfos["customAttributeInfos<br/>SortedRows&lt;CustomAttribute&gt;"]
        fieldRVAInfos["fieldRVAInfos<br/>SortedRows&lt;FieldDef&gt;"]
        assemblyRefInfos["assemblyRefInfos<br/>Rows&lt;AssemblyRef&gt;"]
    end
    
    subgraph "Input Data"
        ModuleDef["ModuleDef<br/>(input module)"]
        Constants["UniqueChunkList&lt;ByteArrayChunk&gt;<br/>(constants)"]
        MethodBodyChunks["MethodBodyChunks<br/>(method bodies)"]
        NetResources["NetResources<br/>(.NET resources)"]
    end
    
    Metadata --> TablesHeap
    Metadata --> StringsHeap
    Metadata --> BlobHeap
    Metadata --> GuidHeap
    Metadata --> USHeap
    Metadata --> PdbHeap
    
    Metadata --> moduleDefInfos
    Metadata --> interfaceImplInfos
    Metadata --> customAttributeInfos
    Metadata --> fieldRVAInfos
    Metadata --> assemblyRefInfos
    
    ModuleDef --> Metadata
    Constants --> Metadata
    MethodBodyChunks --> Metadata
    NetResources --> Metadata
```

**Key Metadata Properties**:

| Property | Type | Purpose |
|----------|------|---------|
| `module` | `ModuleDef` | The module being serialized |
| `tablesHeap` | `TablesHeap` | Contains all 64 metadata tables |
| `stringsHeap` | `StringsHeap` | Stores type names, member names, etc. |
| `blobHeap` | `BlobHeap` | Stores signatures and binary data |
| `guidHeap` | `GuidHeap` | Stores GUIDs (Module MVID, etc.) |
| `usHeap` | `USHeap` | Stores user strings (ldstr instruction) |
| `allTypeDefs` | `TypeDef[]` | Array of all types in the module |
| `options` | `MetadataOptions` | Configuration flags and options |

**Sources**: [src/DotNet/Writer/Metadata.cs:442-580]()

---

## Metadata Creation Process

### Factory Method

The `Metadata.Create()` static method creates a new metadata instance:

```mermaid
graph LR
    Create["Metadata.Create()"] --> NormalMetadata["new NormalMetadata()"]
    NormalMetadata --> InitHeaps["Initialize Heaps"]
    InitHeaps --> CreateRidAllocators["Create RID Allocators"]
    CreateRidAllocators --> Return["Return Metadata Instance"]
    
    ModuleDef["ModuleDef"] --> Create
    Constants["Constants"] --> Create
    MethodBodies["MethodBodies"] --> Create
    NetResources["NetResources"] --> Create
    MetadataOptions["MetadataOptions"] --> Create
```

The factory method in [src/DotNet/Writer/Metadata.cs]() instantiates the concrete `NormalMetadata` class with all necessary heap structures and configuration options.

**Sources**: [src/DotNet/Writer/Metadata.cs:750-850](), [src/DotNet/Writer/ModuleWriterBase.cs:743-769]()

---

### The CreateTables Pipeline

The `CreateTables()` method orchestrates the entire serialization process. It is called from the module writer after initialization:

```mermaid
graph TB
    Start["metadata.CreateTables()"] --> Phase1["Phase 1:<br/>AllocateRids()"]
    Phase1 --> Phase2["Phase 2:<br/>Populate Heaps"]
    Phase2 --> Phase3["Phase 3:<br/>Create Table Rows"]
    Phase3 --> Phase4["Phase 4:<br/>Sort Tables"]
    Phase4 --> Phase5["Phase 5:<br/>Finalize Heaps"]
    Phase5 --> End["Ready for Writing"]
    
    AllocateTypeRids["Allocate TypeDef RIDs"] --> Phase1
    AllocateMethodRids["Allocate MethodDef RIDs"] --> Phase1
    AllocateFieldRids["Allocate FieldDef RIDs"] --> Phase1
    
    AddStrings["Add strings to #Strings"] --> Phase2
    AddBlobs["Add signatures to #Blob"] --> Phase2
    AddGuids["Add GUIDs to #GUID"] --> Phase2
    
    CreateTypeDefRows["Create TypeDef table rows"] --> Phase3
    CreateMethodDefRows["Create Method table rows"] --> Phase3
    CreateCustomAttrRows["Create CustomAttribute rows"] --> Phase3
    
    SortInterfaceImpl["Sort InterfaceImpl table"] --> Phase4
    SortConstant["Sort Constant table"] --> Phase4
    SortCustomAttribute["Sort CustomAttribute table"] --> Phase4
```

**Sources**: [src/DotNet/Writer/Metadata.cs:1000-1500]()

---

## RID Allocation

### What are RIDs?

Row IDs (RIDs) are 1-based indices into metadata tables. Every `TypeDef`, `MethodDef`, `FieldDef`, etc. must have a unique RID within its table. These RIDs are used throughout the metadata to create references between elements.

For example, a `TypeDef` with RID 5 might reference a `MethodDef` with RID 23, creating a parent-child relationship.

### RID Allocation Strategy

The `Metadata` class uses internal tracking collections to assign RIDs:

```mermaid
graph LR
    subgraph "Rows&lt;T&gt; Collection"
        RowsDict["Dictionary&lt;T, uint&gt;<br/>Maps object to RID"]
        Add["Add(T value, uint rid)"]
        TryGetRid["TryGetRid(T value, out uint rid)"]
        
        Add --> RowsDict
        TryGetRid --> RowsDict
    end
    
    subgraph "SortedRows&lt;T, TRow&gt; Collection"
        SortedList["List&lt;Info&gt;<br/>Maintains insertion order"]
        SortedDict["Dictionary&lt;T, uint&gt;<br/>Maps object to RID"]
        Sort["Sort(Comparison&lt;Info&gt;)"]
        
        SortedList --> Sort
        SortedDict --> Sort
    end
    
    TypeDef1["TypeDef #1"] --> Add
    TypeDef2["TypeDef #2"] --> Add
    CustomAttr["CustomAttribute"] --> SortedList
```

**Key Collection Types**:

| Collection | Used For | Sortable? |
|------------|----------|-----------|
| `Rows<T>` | Simple tables (Module, AssemblyRef, etc.) | No |
| `SortedRows<T, TRow>` | Sorted tables (CustomAttribute, Constant, etc.) | Yes |

**Sources**: [src/DotNet/Writer/Metadata.cs:590-656]()

---

### RID Preservation

The `MetadataFlags` enumeration controls RID preservation behavior:

| Flag | Purpose |
|------|---------|
| `PreserveTypeRefRids` | Keep original TypeRef RIDs from input module |
| `PreserveTypeDefRids` | Keep original TypeDef RIDs from input module |
| `PreserveFieldRids` | Keep original Field RIDs from input module |
| `PreserveMethodRids` | Keep original Method RIDs from input module |
| `PreserveAllMethodRids` | Preserve Method, MemberRef, and MethodSpec RIDs |
| `PreserveRids` | Preserve all RIDs in all tables |

RID preservation is critical for:
- **Mixed-mode assemblies**: Native code may reference managed methods by token (RID-based)
- **Size optimization**: Preserving TypeDefOrRef tokens prevents #Blob heap growth
- **Deterministic builds**: Ensures consistent output

**Sources**: [src/DotNet/Writer/Metadata.cs:21-99](), [src/DotNet/Writer/NativeModuleWriter.cs:39-52]()

---

## MDTable and Table Population

### MDTable Structure

The `MDTable<TRow>` class in [src/DotNet/Writer/MDTable.cs:51-161]() manages individual metadata tables:

```mermaid
graph TB
    MDTable["MDTable&lt;TRow&gt;"]
    
    subgraph "Properties"
        Table["Table table<br/>(enum: Table.TypeDef, etc.)"]
        IsEmpty["bool IsEmpty"]
        Rows["int Rows<br/>(number of rows)"]
        IsSorted["bool IsSorted"]
        TableInfo["TableInfo tableInfo<br/>(column metadata)"]
    end
    
    subgraph "Storage"
        cachedDict["Dictionary&lt;TRow, uint&gt;<br/>(row deduplication)"]
        cached["List&lt;TRow&gt;<br/>(actual rows)"]
    end
    
    subgraph "Methods"
        Add["Add(TRow row)<br/>Returns existing or new RID"]
        Create["Create(TRow row)<br/>Always creates new RID"]
        SetReadOnly["SetReadOnly()<br/>Prevents further modification"]
        Indexer["this[uint rid]<br/>Gets/sets row by RID"]
    end
    
    MDTable --> Table
    MDTable --> IsEmpty
    MDTable --> Rows
    MDTable --> IsSorted
    MDTable --> TableInfo
    MDTable --> cachedDict
    MDTable --> cached
    MDTable --> Add
    MDTable --> Create
    MDTable --> SetReadOnly
    MDTable --> Indexer
```

**Row Deduplication**: The `Add()` method checks if an identical row already exists in `cachedDict`. If so, it returns the existing RID instead of creating a duplicate. This creates more compact metadata.

**Sources**: [src/DotNet/Writer/MDTable.cs:51-161]()

---

### Raw Row Structures

Each metadata table has a corresponding raw row structure that represents its binary layout:

```mermaid
graph TB
    subgraph "Example: TypeDef Table"
        RawTypeDefRow["struct RawTypeDefRow"]
        Flags["uint Flags"]
        Name["uint Name<br/>(offset into #Strings)"]
        Namespace["uint Namespace<br/>(offset into #Strings)"]
        Extends["uint Extends<br/>(TypeDefOrRef coded index)"]
        FieldList["uint FieldList<br/>(RID into Field table)"]
        MethodList["uint MethodList<br/>(RID into Method table)"]
        
        RawTypeDefRow --> Flags
        RawTypeDefRow --> Name
        RawTypeDefRow --> Namespace
        RawTypeDefRow --> Extends
        RawTypeDefRow --> FieldList
        RawTypeDefRow --> MethodList
    end
    
    subgraph "Example: MethodDef Table"
        RawMethodRow["struct RawMethodRow"]
        RVA["uint RVA<br/>(method body location)"]
        ImplFlags["ushort ImplFlags"]
        MethodFlags["ushort Flags"]
        MethodName["uint Name<br/>(offset into #Strings)"]
        Signature["uint Signature<br/>(offset into #Blob)"]
        ParamList["uint ParamList<br/>(RID into Param table)"]
        
        RawMethodRow --> RVA
        RawMethodRow --> ImplFlags
        RawMethodRow --> MethodFlags
        RawMethodRow --> MethodName
        RawMethodRow --> Signature
        RawMethodRow --> ParamList
    end
```

These raw row structures are defined in the ECMA-335 specification and must match the expected binary format exactly.

**Sources**: [src/DotNet/MD/RawRow.cs]() (structure definitions)

---

### Table Population Example

Here's how a `TypeDef` is converted into a table row:

```mermaid
sequenceDiagram
    participant TD as TypeDef (in-memory)
    participant M as Metadata
    participant SH as StringsHeap
    participant TT as TypeDefTable<br/>(MDTable&lt;RawTypeDefRow&gt;)
    
    M->>TD: Visit TypeDef
    M->>M: Allocate RID = 5
    TD->>M: Get Name "MyClass"
    M->>SH: Add "MyClass"
    SH-->>M: Return offset 0x1234
    TD->>M: Get Namespace "MyNamespace"
    M->>SH: Add "MyNamespace"
    SH-->>M: Return offset 0x1240
    TD->>M: Get BaseType
    M->>M: Resolve to coded index
    TD->>M: Get FieldList (first field RID)
    TD->>M: Get MethodList (first method RID)
    
    M->>TT: Create RawTypeDefRow
    Note over TT: Flags=0x00000001<br/>Name=0x1234<br/>Namespace=0x1240<br/>Extends=0x00000002<br/>FieldList=0x00000001<br/>MethodList=0x00000001
    TT->>TT: Add(row) or Create(row)
    TT-->>M: Return RID 5
```

**Sources**: [src/DotNet/Writer/Metadata.cs]() (type serialization logic)

---

## Heap Construction

### The Four Primary Heaps

The metadata writer creates four primary heaps:

```mermaid
graph TB
    subgraph "#Strings Heap"
        StringsDesc["Stores UTF-8 strings:<br/>- Type names<br/>- Member names<br/>- Namespaces"]
        StringsImpl["StringsHeap class<br/>Uses Dictionary for deduplication"]
    end
    
    subgraph "#Blob Heap"
        BlobDesc["Stores binary blobs:<br/>- Method signatures<br/>- Field signatures<br/>- Custom attribute values"]
        BlobImpl["BlobHeap class<br/>Uses byte comparison for deduplication"]
    end
    
    subgraph "#GUID Heap"
        GuidDesc["Stores GUIDs:<br/>- Module MVID<br/>- Type GUIDs (rare)"]
        GuidImpl["GuidHeap class<br/>16-byte aligned entries"]
    end
    
    subgraph "#US Heap"
        USDesc["Stores user strings:<br/>- ldstr instruction operands<br/>- Unicode strings"]
        USImpl["USHeap class<br/>Length-prefixed Unicode"]
    end
```

**Heap Offset Encoding**: Most heap offsets are stored as 2-byte or 4-byte values in table columns, depending on heap size. If a heap exceeds 64KB, the entire table uses 4-byte offsets.

**Sources**: [src/DotNet/Writer/Metadata.cs:456-461]()

---

### Strings Heap

The `StringsHeap` stores all non-user strings:

```mermaid
graph LR
    subgraph "String Addition"
        TypeName["Type name:<br/>'System.String'"]
        MethodName["Method name:<br/>'ToString'"]
        Namespace["Namespace:<br/>'System'"]
    end
    
    subgraph "StringsHeap"
        Dict["Dictionary&lt;string, uint&gt;<br/>Deduplication map"]
        Data["byte[] data<br/>UTF-8 encoded, null-terminated"]
        GetOffset["GetOffset(string s)<br/>Returns offset or adds new"]
    end
    
    TypeName --> GetOffset
    MethodName --> GetOffset
    Namespace --> GetOffset
    GetOffset --> Dict
    GetOffset --> Data
```

**Offset 0 Special Case**: By convention, offset 0 in the #Strings heap contains an empty string. This allows any reference to offset 0 to represent an empty string.

**Preservation**: If `MetadataFlags.PreserveStringsOffsets` is set, the original #Strings heap is preserved byte-for-byte in the new file.

**Sources**: [src/DotNet/Writer/StringsHeap.cs]()

---

### Blob Heap

The `BlobHeap` stores signatures and other binary data:

```mermaid
graph TB
    subgraph "Signature Writing"
        MethodSig["MethodSig<br/>(e.g., 'int Method(string)')"]
        Writer["SignatureWriter"]
        BlobStream["MemoryStream<br/>(temporary buffer)"]
        CompressedLength["Write compressed length prefix"]
        SignatureData["Write signature bytes"]
    end
    
    subgraph "BlobHeap Storage"
        AddBlob["Add(byte[] data)"]
        CheckDup["Check for duplicate blob"]
        NewOffset["Allocate new offset"]
        ReturnOffset["Return offset"]
    end
    
    MethodSig --> Writer
    Writer --> BlobStream
    BlobStream --> CompressedLength
    CompressedLength --> SignatureData
    SignatureData --> AddBlob
    AddBlob --> CheckDup
    CheckDup -->|Duplicate| ReturnOffset
    CheckDup -->|New| NewOffset
    NewOffset --> ReturnOffset
```

**Blob Format**: Each blob is prefixed with a compressed length (1, 2, or 4 bytes) followed by the blob data.

**Sources**: [src/DotNet/Writer/BlobHeap.cs]()

---

### GUID Heap

The `GuidHeap` stores GUIDs as 16-byte entries:

```mermaid
graph LR
    subgraph "GUID Addition"
        ModuleMVID["Module MVID<br/>(Module Version ID)"]
        TypeGuid["Type GUID<br/>(ComImport attribute)"]
    end
    
    subgraph "GuidHeap"
        GuidList["List&lt;Guid&gt;"]
        Add["Add(Guid guid)<br/>Returns 1-based index"]
    end
    
    ModuleMVID --> Add
    TypeGuid --> Add
    Add --> GuidList
```

**Index Convention**: The GUID heap uses 1-based indexing. Index 0 means "no GUID". Index 1 refers to the first GUID (bytes 0-15), index 2 refers to the second GUID (bytes 16-31), etc.

**Sources**: [src/DotNet/Writer/GuidHeap.cs]()

---

### US Heap (User Strings)

The `USHeap` stores Unicode strings used by the `ldstr` IL instruction:

```mermaid
graph LR
    subgraph "User String Sources"
        LdstrInstr["ldstr 'Hello, World!'"]
        Literal["String literal in code"]
    end
    
    subgraph "USHeap"
        AddUnicode["Add(string s)"]
        Encoding["UTF-16LE encoding"]
        LengthPrefix["Compressed length prefix"]
        TrailingByte["Trailing byte<br/>(character info)"]
    end
    
    LdstrInstr --> AddUnicode
    Literal --> AddUnicode
    AddUnicode --> LengthPrefix
    LengthPrefix --> Encoding
    Encoding --> TrailingByte
```

**Trailing Byte**: The #US heap has a peculiar trailing byte after each string that indicates whether the string contains special characters (high Unicode, control characters, etc.).

**Sources**: [src/DotNet/Writer/USHeap.cs]()

---

## Table Sorting Requirements

### Sorted Tables

According to ECMA-335, certain metadata tables must be sorted by specific columns:

```mermaid
graph TB
    subgraph "Sorted Tables"
        InterfaceImpl["InterfaceImpl<br/>Sorted by: Class"]
        Constant["Constant<br/>Sorted by: Parent"]
        CustomAttribute["CustomAttribute<br/>Sorted by: Parent"]
        FieldMarshal["FieldMarshal<br/>Sorted by: Parent"]
        DeclSecurity["DeclSecurity<br/>Sorted by: Parent"]
        ClassLayout["ClassLayout<br/>Sorted by: Parent"]
        FieldLayout["FieldLayout<br/>Sorted by: Field"]
        MethodSemantics["MethodSemantics<br/>Sorted by: Association"]
        MethodImpl["MethodImpl<br/>Sorted by: Class"]
        ImplMap["ImplMap<br/>Sorted by: MemberForwarded"]
        FieldRVA["FieldRVA<br/>Sorted by: Field"]
        NestedClass["NestedClass<br/>Sorted by: NestedClass"]
        GenericParam["GenericParam<br/>Sorted by: Owner"]
        GenericParamConstraint["GenericParamConstraint<br/>Sorted by: Owner"]
    end
    
    SortedRows["SortedRows&lt;T, TRow&gt;"] --> InterfaceImpl
    SortedRows --> Constant
    SortedRows --> CustomAttribute
    SortedRows --> FieldMarshal
    SortedRows --> DeclSecurity
    SortedRows --> ClassLayout
    SortedRows --> FieldLayout
    SortedRows --> MethodSemantics
    SortedRows --> MethodImpl
    SortedRows --> ImplMap
    SortedRows --> FieldRVA
    SortedRows --> NestedClass
    SortedRows --> GenericParam
    SortedRows --> GenericParamConstraint
```

**Why Sorting Matters**: Sorted tables enable binary search operations by the CLR at runtime. For example, finding all custom attributes on a type requires searching the CustomAttribute table by Parent column.

**Sources**: [src/DotNet/Writer/Metadata.cs:463-485]()

---

### Sort Implementation

The `SortedRows<T, TRow>` collection handles sorting:

```mermaid
sequenceDiagram
    participant M as Metadata
    participant SR as SortedRows&lt;CustomAttribute, RawCustomAttributeRow&gt;
    participant List as List&lt;Info&gt;
    participant Dict as Dictionary&lt;CustomAttribute, uint&gt;
    
    M->>SR: Add rows during population
    Note over SR: Rows stored in insertion order
    
    M->>SR: Sort(comparison)
    SR->>List: Sort with stable comparison
    Note over List: Primary: Parent column<br/>Secondary: Original RID (stable)
    
    SR->>Dict: Clear and rebuild RID mapping
    loop For each sorted row
        SR->>Dict: Map row to new RID
    end
    
    SR-->>M: Sorting complete
```

**Stable Sorting**: The sort is stable, meaning rows with equal sort keys maintain their original insertion order. This is implemented by using the original RID as a secondary sort key.

**Sources**: [src/DotNet/Writer/Metadata.cs:611-627]()

---

## Binary Writing

### MDTableWriter

The `MDTableWriter` class in [src/DotNet/Writer/MDTableWriter.cs]() provides static methods for writing each table type:

```mermaid
graph LR
    subgraph "Writing Process"
        GetTableInfo["Get TableInfo<br/>(column metadata)"]
        IterateRows["Iterate through rows"]
        WriteColumns["Write each column"]
        HandleHeapOffsets["Resolve heap offsets"]
        HandleCodedIndices["Encode coded indices"]
    end
    
    subgraph "Column Writing"
        Write24["Write24()<br/>(2 or 4 bytes based on size)"]
        WriteUInt16["WriteUInt16()"]
        WriteUInt32["WriteUInt32()"]
    end
    
    GetTableInfo --> IterateRows
    IterateRows --> WriteColumns
    WriteColumns --> HandleHeapOffsets
    WriteColumns --> HandleCodedIndices
    HandleHeapOffsets --> Write24
    HandleCodedIndices --> Write24
```

**Example: Writing TypeDef Table**:

```
For each TypeDef row:
  1. WriteUInt32(row.Flags)                    // 4 bytes
  2. columns[1].Write24(#Strings offset)       // 2 or 4 bytes
  3. columns[2].Write24(#Strings offset)       // 2 or 4 bytes  
  4. columns[3].Write24(coded index)           // 2 or 4 bytes
  5. columns[4].Write24(Field RID)             // 2 or 4 bytes
  6. columns[5].Write24(Method RID)            // 2 or 4 bytes
```

**Sources**: [src/DotNet/Writer/MDTableWriter.cs:59-76]()

---

### Column Size Determination

Table columns are either 2 or 4 bytes wide, depending on the table and heap sizes:

```mermaid
graph TB
    subgraph "Column Size Rules"
        HeapOffset["Heap Offset Column"]
        TableIndex["Table Index Column"]
        CodedIndex["Coded Index Column"]
    end
    
    subgraph "Size Calculation"
        HeapSize["Check heap size"]
        TableRowCount["Check table row count"]
        CodedIndexSize["Check all referenced table sizes"]
    end
    
    HeapOffset --> HeapSize
    HeapSize -->|"> 64KB"| Use4Bytes["Use 4 bytes"]
    HeapSize -->|"<= 64KB"| Use2Bytes["Use 2 bytes"]
    
    TableIndex --> TableRowCount
    TableRowCount -->|"> 65535 rows"| Use4Bytes
    TableRowCount -->|"<= 65535 rows"| Use2Bytes
    
    CodedIndex --> CodedIndexSize
    CodedIndexSize -->|"Max > threshold"| Use4Bytes
    CodedIndexSize -->|"Max <= threshold"| Use2Bytes
```

**Coded Indices**: Certain columns use coded indices to reference multiple table types. For example, the `TypeDefOrRef` coded index can reference a TypeDef, TypeRef, or TypeSpec. The index encodes both the table type (in low bits) and the RID (in high bits).

**Sources**: [src/DotNet/MD/TableInfo.cs]() (column metadata)

---

## Metadata Options and Flags

### MetadataOptions Class

The `MetadataOptions` class in [src/DotNet/Writer/Metadata.cs:227-361]() controls serialization behavior:

```mermaid
graph TB
    subgraph "MetadataOptions"
        MetadataHeaderOptions["MetadataHeaderOptions<br/>Runtime version string"]
        TablesHeapOptions["TablesHeapOptions<br/>Major/minor version"]
        Flags["MetadataFlags<br/>Preservation and optimization"]
        CustomHeaps["List&lt;IHeap&gt; CustomHeaps<br/>Additional heaps"]
    end
    
    subgraph "Common Flags"
        PreserveRids["PreserveRids<br/>Keep all RIDs"]
        PreserveHeaps["PreserveStringsOffsets<br/>PreserveUSOffsets<br/>PreserveBlobOffsets"]
        KeepOldMaxStack["KeepOldMaxStack<br/>Don't recalculate"]
        NoMethodBodies["NoMethodBodies<br/>Skip method body serialization"]
        AlwaysCreateHeaps["AlwaysCreateGuidHeap<br/>AlwaysCreateStringsHeap<br/>etc."]
    end
    
    MetadataOptions --> MetadataHeaderOptions
    MetadataOptions --> TablesHeapOptions
    MetadataOptions --> Flags
    MetadataOptions --> CustomHeaps
    
    Flags --> PreserveRids
    Flags --> PreserveHeaps
    Flags --> KeepOldMaxStack
    Flags --> NoMethodBodies
    Flags --> AlwaysCreateHeaps
```

**Sources**: [src/DotNet/Writer/Metadata.cs:227-361]()

---

### Important Flags

| Flag | Purpose | Use Case |
|------|---------|----------|
| `PreserveRids` | Preserve all RIDs in all tables | Mixed-mode assemblies, deterministic builds |
| `PreserveStringsOffsets` | Preserve #Strings heap byte-for-byte | Maximum compatibility |
| `PreserveBlobOffsets` | Preserve #Blob heap byte-for-byte | Size optimization, obfuscation |
| `PreserveExtraSignatureData` | Keep extra bytes after signatures | Obfuscator compatibility |
| `KeepOldMaxStack` | Don't recalculate max stack | Trust original values |
| `AlwaysCreateGuidHeap` | Create #GUID even if empty | Tool compatibility |
| `NoMethodBodies` | Skip method body serialization | Metadata-only files |
| `OptimizeCustomAttributeSerializedTypeNames` | Optimize type names in custom attributes | Smaller assemblies |

**Sources**: [src/DotNet/Writer/Metadata.cs:21-197]()

---

## Advanced Topics

### Portable PDB Metadata

When writing portable PDB files, the metadata serialization includes additional tables:

```mermaid
graph TB
    subgraph "Portable PDB Tables"
        Document["Document<br/>Source files"]
        MethodDebugInformation["MethodDebugInformation<br/>Sequence points"]
        LocalScope["LocalScope<br/>Variable scopes"]
        LocalVariable["LocalVariable<br/>Local variables"]
        LocalConstant["LocalConstant<br/>Local constants"]
        ImportScope["ImportScope<br/>Using statements"]
        StateMachineMethod["StateMachineMethod<br/>Async/iterator methods"]
        CustomDebugInformation["CustomDebugInformation<br/>Custom debug info"]
    end
    
    subgraph "PDB Heap"
        PdbHeap["PdbHeap<br/>#Pdb stream"]
        PdbId["PDB ID (GUID)"]
        EntryPoint["Entry point token"]
        ReferencedTables["Referenced type system tables"]
    end
    
    Document --> MethodDebugInformation
    MethodDebugInformation --> LocalScope
    LocalScope --> LocalVariable
    LocalScope --> LocalConstant
    ImportScope --> LocalScope
    StateMachineMethod --> MethodDebugInformation
    CustomDebugInformation --> Document
    
    PdbHeap --> PdbId
    PdbHeap --> EntryPoint
    PdbHeap --> ReferencedTables
```

The `DebugMetadataKind` parameter in `Metadata.Create()` controls whether portable PDB tables are included.

**Sources**: [src/DotNet/Writer/Metadata.cs:372-385](), [src/DotNet/Writer/ModuleWriterBase.cs:748-753]()

---

### Method Body RVA Updates

After table creation, method RVAs must be updated:

```mermaid
sequenceDiagram
    participant MW as ModuleWriter
    participant MD as Metadata
    participant MT as Method Table
    participant MB as MethodBodies
    
    MW->>MD: CreateTables()
    Note over MD: Tables created with RVA=0
    
    MW->>MW: CalculateRvasAndFileOffsets()
    Note over MB: Method bodies assigned RVAs
    
    MW->>MD: UpdateMethodAndFieldRvas()
    loop For each method
        MD->>MB: Get method body RVA
        MD->>MT: Update Method table row RVA
    end
    
    Note over MT: Method table now has correct RVAs
```

The method bodies are written to the `.text` section, and their RVAs are computed during the offset calculation phase. The metadata tables are then updated with these RVAs before the final write.

**Sources**: [src/DotNet/Writer/Metadata.cs]() (UpdateMethodAndFieldRvas method)

---

### Field RVA Updates

Similar to method RVAs, field RVAs for fields with initial values must be updated:

```mermaid
graph LR
    subgraph "Field with InitialValue"
        FieldDef["FieldDef<br/>(static field)"]
        InitialValue["InitialValue<br/>(byte array)"]
        ByteArrayChunk["ByteArrayChunk<br/>(in constants section)"]
    end
    
    subgraph "FieldRVA Table"
        RawFieldRVARow["RawFieldRVARow"]
        RVA["uint RVA"]
        Field["uint Field<br/>(Field table RID)"]
    end
    
    FieldDef --> InitialValue
    InitialValue --> ByteArrayChunk
    ByteArrayChunk -->|RVA assigned| RVA
    FieldDef -->|RID| Field
    RVA --> RawFieldRVARow
    Field --> RawFieldRVARow
```

**Sources**: [src/DotNet/Writer/Metadata.cs]() (field RVA tracking)

---

## Events and Progress Reporting

### MetadataEvent Enumeration

The metadata writer raises events at various stages:

```mermaid
graph LR
    Begin["MetadataEvent.Begin"] --> BeginCreateTables["MetadataEvent.BeginCreateTables"]
    BeginCreateTables --> AllocRid["MetadataEvent.AllocateRid..."]
    AllocRid --> EndCreateTables["MetadataEvent.EndCreateTables"]
    EndCreateTables --> BeforeSortTables["MetadataEvent.BeforeSortTables"]
    BeforeSortTables --> MostTablesSorted["MetadataEvent.MostTablesSorted"]
    MostTablesSorted --> End["MetadataEvent.End"]
```

Listeners can subscribe to `Metadata.MetadataEvent` to receive notifications and potentially modify the metadata during serialization.

**Sources**: [src/DotNet/Writer/Metadata.cs:505](), [src/DotNet/Writer/MetadataEvent.cs]()

---

### Progress Reporting

The metadata writer also reports progress via the `ProgressUpdated` event:

```mermaid
sequenceDiagram
    participant MD as Metadata
    participant Listener as Event Listener
    
    MD->>Listener: ProgressUpdated (0.0)
    Note over MD: Begin table creation
    
    MD->>Listener: ProgressUpdated (0.3)
    Note over MD: RIDs allocated
    
    MD->>Listener: ProgressUpdated (0.6)
    Note over MD: Tables populated
    
    MD->>Listener: ProgressUpdated (0.9)
    Note over MD: Tables sorted
    
    MD->>Listener: ProgressUpdated (1.0)
    Note over MD: Complete
```

**Sources**: [src/DotNet/Writer/Metadata.cs:510]()

---

## Performance Considerations

### Deduplication Strategies

The metadata writer uses several deduplication strategies to minimize output size:

| Strategy | Used By | Benefit |
|----------|---------|---------|
| String deduplication | StringsHeap | Identical strings stored once |
| Blob deduplication | BlobHeap | Identical signatures stored once |
| Row deduplication | MDTable<TRow>.Add() | Identical table rows stored once |
| Method body sharing | MethodBodyChunks | Identical method bodies stored once |

**Trade-off**: Deduplication increases memory usage during serialization but produces smaller output files.

**Sources**: [src/DotNet/Writer/MDTable.cs:112-118]()

---

### Memory Usage

The metadata serialization process is memory-intensive because it maintains:

1. All in-memory metadata objects (TypeDef, MethodDef, etc.)
2. All table rows (raw row structures)
3. All heap data (strings, blobs, GUIDs)
4. Deduplication dictionaries

For large assemblies (1000+ types), this can consume significant memory. The `NormalMetadata` implementation attempts to minimize allocations where possible.

**Sources**: [src/DotNet/Writer/Metadata.cs]()

---

## Summary

The metadata serialization process is the core of dnlib's module writing functionality:

1. **RID Allocation**: Every metadata element receives a unique Row ID
2. **Table Population**: In-memory objects are converted to raw table rows
3. **Heap Construction**: Strings, blobs, and GUIDs are added to heaps with deduplication
4. **Table Sorting**: Required tables are sorted per ECMA-335 specification
5. **Binary Writing**: Tables and heaps are serialized to the output stream

The `Metadata` class orchestrates this entire process, with `MDTable<TRow>` managing individual tables and various heap classes managing string and binary data storage.

**Key Classes**:
- `Metadata` - Central coordinator
- `MDTable<TRow>` - Table management
- `StringsHeap`, `BlobHeap`, `GuidHeap`, `USHeap` - Heap management
- `MDTableWriter` - Binary serialization

**Sources**: [src/DotNet/Writer/Metadata.cs](), [src/DotNet/Writer/MDTable.cs](), [src/DotNet/Writer/MDTableWriter.cs]()

---

# Page: PE File Generation

# PE File Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



## Purpose and Scope

This page documents how dnlib generates Portable Executable (PE) files when writing .NET assemblies. It covers the PE file structure, headers, sections, data directories, and the mechanics of RVA/offset calculation, strong name signing, and checksum computation.

For information about the overall module writing pipeline and events, see [Module Writer Architecture](#7.1). For metadata serialization (tables and heaps), see [Metadata Serialization](#7.2). For PDB file generation, see [PDB File Writing](#7.4).

---

## PE File Structure Overview

A .NET PE file consists of the following components, written in order:

1. **DOS Header** - Legacy DOS stub (128 bytes at file offset 0)
2. **PE Signature** - "PE\0\0" signature
3. **COFF File Header** - Machine type, section count, characteristics
4. **Optional Header** - Entry point, image base, alignment values, data directories
5. **Section Headers** - Array of section descriptors
6. **Section Data** - Actual content of each section (aligned to file alignment)

The `ModuleWriter` class orchestrates this process through an 8-phase pipeline:

```mermaid
flowchart TD
    Initialize["1. Initialize()<br/>CreateSections()<br/>CreateChunks()<br/>AddChunksToSections()"]
    CreateTables["2. metadata.CreateTables()"]
    WritePdb["3. WritePdbFile()"]
    CalcOffsets["4. CalculateRvasAndFileOffsets()"]
    WriteChunks["5. WriteChunks()"]
    StrongName["6. StrongNameSign()"]
    Checksum["7. WriteCheckSum()"]
    
    Initialize --> CreateTables
    CreateTables --> WritePdb
    WritePdb --> CalcOffsets
    CalcOffsets --> WriteChunks
    WriteChunks --> StrongName
    StrongName --> Checksum
```

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:146-281]()

---

## PEHeaders Class

The `PEHeaders` class is responsible for generating the DOS header, PE file header, optional header, and section headers. It implements `IChunk` and is always the first chunk written to the output file.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `StartupStub` | `StartupStub` | Native entry point (for EXE files) |
| `ImageCor20Header` | `ImageCor20Header` | .NET CLR header |
| `ImportAddressTable` | `ImportAddressTable` | IAT for native imports |
| `ImportDirectory` | `ImportDirectory` | Import directory |
| `Win32Resources` | `Win32ResourcesChunk` | Win32 resources (.rsrc) |
| `RelocDirectory` | `RelocDirectory` | Base relocations |
| `DebugDirectory` | `DebugDirectory` | Debug information |
| `IsExeFile` | `bool` | True for EXE, false for DLL |
| `SectionAlignment` | `uint` | Virtual alignment (typically 0x2000) |
| `FileAlignment` | `uint` | File alignment (typically 0x200) |
| `ImageBase` | `ulong` | Preferred load address |

### DOS Header

The DOS header is a fixed 128-byte structure containing the classic DOS stub that displays "This program cannot be run in DOS mode" when executed in DOS. The last 4 bytes point to the PE signature offset (always 0x80 in dnlib).

**Sources:** [src/DotNet/Writer/PEHeaders.cs:185-202]()

### PE File Header (COFF Header)

The PE file header follows the PE signature and contains:

```mermaid
graph LR
    Machine["Machine<br/>(I386, AMD64, ARM64, etc.)"]
    NumberOfSections["NumberOfSections<br/>(section count)"]
    TimeDateStamp["TimeDateStamp<br/>(build timestamp)"]
    Characteristics["Characteristics<br/>(DLL/EXE, 32-bit, etc.)"]
    
    Machine --> NumberOfSections
    NumberOfSections --> TimeDateStamp
    TimeDateStamp --> Characteristics
```

The `Characteristics` field is automatically adjusted based on `IsExeFile` - the `Dll` bit is set/cleared accordingly. For 64-bit files, `Bit32Machine` is cleared and `LargeAddressAware` is set.

**Sources:** [src/DotNet/Writer/PEHeaders.cs:350-357](), [src/DotNet/Writer/ModuleWriterBase.cs:431-436]()

### Optional Header

The optional header differs between 32-bit (0xE0 bytes) and 64-bit (0xF0 bytes) images. Key fields include:

| Field | Description |
|-------|-------------|
| `Magic` | 0x010B (32-bit) or 0x020B (64-bit) |
| `MajorLinkerVersion` | Linker version (default 11) |
| `AddressOfEntryPoint` | RVA of entry point (native or managed) |
| `ImageBase` | Preferred load address |
| `SectionAlignment` | Virtual memory alignment |
| `FileAlignment` | Disk file alignment |
| `SizeOfImage` | Total virtual size of image |
| `SizeOfHeaders` | Size of headers before first section |
| `CheckSum` | PE checksum (calculated after writing) |
| `Subsystem` | WindowsGUI or WindowsCUI |
| `DllCharacteristics` | NxCompat, ASLR, TerminalServerAware, etc. |

**Sources:** [src/DotNet/Writer/PEHeaders.cs:363-427]()

### Data Directories

The optional header ends with 16 data directories that point to various structures:

```mermaid
graph TD
    Dir0["0: Export Directory"]
    Dir1["1: Import Directory"]
    Dir2["2: Resource Directory"]
    Dir5["5: Base Relocation Table"]
    Dir6["6: Debug Directory"]
    Dir12["12: Import Address Table"]
    Dir14["14: CLR Runtime Header"]
    
    Dir0 -.optional.-> ExportDir["ManagedExportsWriter"]
    Dir1 --> ImportDir["ImportDirectory"]
    Dir2 --> WinRes["Win32ResourcesChunk"]
    Dir5 --> RelocDir["RelocDirectory"]
    Dir6 --> DebugDir["DebugDirectory"]
    Dir12 --> IAT["ImportAddressTable"]
    Dir14 --> Cor20["ImageCor20Header"]
```

Each data directory is 8 bytes: 4-byte RVA + 4-byte size. Unused directories are written as zeros.

**Sources:** [src/DotNet/Writer/PEHeaders.cs:429-444]()

---

## PE Sections

Sections are contiguous regions of memory/disk that contain code, data, or resources. Each section has its own characteristics (readable, writable, executable, etc.).

### Section Creation

`ModuleWriter` creates sections in `CreateSections()`:

```mermaid
graph LR
    mvid[".mvid section"]
    text[".text section"]
    sdata[".sdata section"]
    rsrc[".rsrc section"]
    reloc[".reloc section"]
    
    mvid -.optional.-> text
    text --> sdata
    sdata --> rsrc
    rsrc --> reloc
    
    mvid -.contains.-> mvidData["MVID GUID (16 bytes)"]
    text -.contains.-> textData["IAT, COR20, metadata,<br/>code, resources"]
    sdata -.contains.-> sdataData["Managed export vtables"]
    rsrc -.contains.-> rsrcData["Win32 resources"]
    reloc -.contains.-> relocData["Base relocations"]
```

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:170-180]()

### .mvid Section (Optional)

Created when `ModuleWriterOptions.AddMvidSection` is true. Contains the module's MVID (Module Version ID) GUID in raw binary form. This is a Roslyn convention for deterministic builds.

Characteristics: `0x42000040` (initialized data, readable, discardable)

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:212-213](), [src/DotNet/Writer/ModuleWriterBase.cs:439-451]()

### .text Section

The primary section containing all managed code and metadata. Characteristics: `0x60000020` (code, executable, readable).

Chunks added to `.text` (in order):

1. `ImportAddressTable` - IAT entries for `mscoree.dll!_CorExeMain` or `_CorDllMain`
2. `ImageCor20Header` - CLR header pointing to metadata, resources, strong name signature
3. `StrongNameSignature` - Reserved space for strong name signature (if signing)
4. `Constants` - Field initial values and other constant data
5. `MethodBodies` - CIL method bodies
6. `NetResources` - .NET resources (manifest resources)
7. `Metadata` - .NET metadata (tables and heaps)
8. `DebugDirectory` - PDB debug information
9. `ImportDirectory` - Import directory table
10. `StartupStub` - Native entry point code

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:214-224]()

### .sdata Section

Created only when exporting managed methods (DllExport). Contains the export address table and export name table. Characteristics: `0xC0000040` (initialized data, readable, writable).

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:175](), [src/DotNet/Writer/ModuleWriter.cs:225]()

### .rsrc Section

Contains Win32 resources if present. Characteristics: `0x40000040` (initialized data, readable).

Resources can be provided through:
- `ModuleWriterOptions.Win32Resources` - explicitly provided resources
- `module.Win32Resources` - resources from the original module
- `ModuleWriterOptions.NoWin32Resources` - disables resource writing

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:164-168](), [src/DotNet/Writer/ModuleWriter.cs:226-227]()

### .reloc Section

Contains base relocation entries needed if the PE is loaded at a different address than `ImageBase`. Characteristics: `0x42000040` (initialized data, readable, discardable).

The reloc section is removed if:
- No relocations are needed (`relocDirectory.NeedsRelocSection` is false)
- No managed exports exist
- No startup stub is needed

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:246-247]()

---

## Chunks and Data Directories

Chunks are individual data structures that are assigned file offsets and RVAs during the writing process. All chunks implement the `IChunk` interface.

### ImageCor20Header

The CLR header (also known as the COR20 header) is a 72-byte structure that identifies the file as a .NET assembly. It's always present in .NET PE files.

```mermaid
graph TD
    Cor20["ImageCor20Header<br/>(72 bytes)"]
    
    Cor20 --> Metadata["Metadata<br/>(RVA + Size)"]
    Cor20 --> Resources["Resources<br/>(RVA + Size)"]
    Cor20 --> StrongName["StrongNameSignature<br/>(RVA + Size)"]
    Cor20 --> Flags["Flags<br/>(ILOnly, 32BitRequired, etc.)"]
    Cor20 --> EntryPoint["EntryPointToken<br/>(Method/File token or RVA)"]
    
    Metadata --> MetadataChunk["Metadata chunk<br/>in .text section"]
    Resources --> ResourcesChunk["NetResources chunk<br/>in .text section"]
    StrongName --> SNChunk["StrongNameSignature chunk<br/>in .text section"]
```

Key fields:
- `cb` - Header size (always 72)
- `MajorRuntimeVersion` / `MinorRuntimeVersion` - CLR version (typically 2.5)
- `MetaData` - Data directory pointing to .NET metadata
- `Flags` - ComImageFlags (ILOnly, 32BitRequired, StrongNameSigned, etc.)
- `EntryPointToken` - Managed entry point token or native entry point RVA
- `Resources` - Data directory pointing to .NET resources
- `StrongNameSignature` - Data directory pointing to strong name signature
- `CodeManagerTable` - Reserved (always 0)
- `VTableFixups` - Used for C++/CLI mixed-mode assemblies

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:197](), [src/DotNet/Writer/ModuleWriter.cs:297-299](), [src/DotNet/Writer/ModuleWriterBase.cs:370-386]()

### ImportAddressTable and ImportDirectory

For managed-only assemblies, dnlib creates a minimal import structure that imports a single function from `mscoree.dll`:
- `_CorExeMain` for EXE files
- `_CorDllMain` for DLL files

```mermaid
flowchart LR
    IAT["ImportAddressTable<br/>(in .text)"]
    ImportDir["ImportDirectory<br/>(in .text)"]
    StartupStub["StartupStub<br/>(in .text)"]
    
    StartupStub -->|"jumps to"| IAT
    ImportDir -->|"points to"| IAT
    IAT -->|"resolved to"| mscoree["mscoree.dll<br/>_CorExeMain or _CorDllMain"]
```

The `ImportAddressTable` is 8 bytes (32-bit) or 16 bytes (64-bit) - one pointer-sized entry plus a null terminator. The `ImportDirectory` contains the import descriptor structure.

These are only created if `needStartupStub` is true, which happens when:
- The assembly is an EXE file
- The assembly exports managed methods
- The target machine is x86

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:191-192](), [src/DotNet/Writer/ModuleWriter.cs:249-251]()

### StartupStub

The startup stub is a small piece of native code that serves as the PE entry point. It performs an indirect jump through the IAT to call `_CorExeMain` or `_CorDllMain`.

For x86:
```
FF 25 [IAT_RVA]    ; jmp dword ptr [IAT_RVA]
```

For x64:
```
48 A1 [IAT_RVA]    ; mov rax, qword ptr [IAT_RVA]
FF E0              ; jmp rax
```

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:193](), [src/DotNet/Writer/ModuleWriter.cs:288-290]()

### StrongNameSignature

A placeholder chunk that reserves space for the strong name signature. The actual signature is computed and written after all other data has been written.

The size depends on the strong name key:
- Delay signed: public key size minus 0x20 bytes (or 0x80 if smaller)
- Fully signed: signature size from the strong name key

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:723-736]()

### RelocDirectory

Contains base relocation entries. For most managed assemblies, there's typically one relocation for the startup stub's jump instruction. Each relocation is 2 bytes specifying the type and offset within a 4KB page.

The reloc directory uses a page-based format:
- 8-byte header per page (RVA + block size)
- Array of 2-byte relocation entries
- Padding to 4-byte boundary

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:187](), [src/DotNet/Writer/ModuleWriter.cs:295]()

### DebugDirectory

Contains debug information entries. Each entry is 28 bytes and describes debug information such as:
- CodeView record (PDB path and GUID)
- Reproducible build marker (deterministic builds)
- PDB checksum
- Embedded portable PDB

The debug directory is created by `CreateDebugDirectory()` and populated during PDB writing.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:842-845](), [src/DotNet/Writer/ModuleWriter.cs:222](), [src/DotNet/Writer/ModuleWriter.cs:296]()

### Win32ResourcesChunk

Wraps Win32 resources in a chunk. Win32 resources are organized in a tree structure:
- Type level (RT_ICON, RT_VERSION, etc.)
- Name level
- Language level
- Actual data

The `Win32Resources` class (from `dnlib.W32Resources`) builds this tree structure, which `Win32ResourcesChunk` serializes.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:766-769](), [src/DotNet/Writer/ModuleWriter.cs:294]()

### ManagedExportsWriter

Handles exporting managed methods as native exports. This enables creating .NET DLLs that can be loaded by native code via `LoadLibrary` and `GetProcAddress`.

It creates:
- Export directory in data directory index 0
- Export address table and name table in `.sdata` section
- VTable fixups for method pointers

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:199](), [src/DotNet/Writer/ModuleWriter.cs:232-234](), [src/DotNet/Writer/ModuleWriter.cs:300]()

---

## RVA and File Offset Calculation

After all chunks are created and added to sections, dnlib calculates the file offset and RVA for each chunk. This is a critical phase that determines the final layout of the PE file.

### Calculation Process

```mermaid
flowchart TD
    Start["CalculateRvasAndFileOffsets()"]
    
    Start --> PEHeaders["1. PEHeaders<br/>offset=0, rva=0"]
    PEHeaders --> Sections["2. For each section"]
    
    Sections --> AlignFile["Align to file alignment<br/>(typically 0x200)"]
    AlignFile --> SetSection["Set section offset and RVA"]
    SetSection --> Chunks["3. For each chunk in section"]
    
    Chunks --> ChunkAlign["Check chunk alignment"]
    ChunkAlign --> SetChunk["chunk.SetOffset(offset, rva)"]
    SetChunk --> NextChunk["offset += chunk.GetFileLength()<br/>rva += chunk.GetVirtualSize()"]
    NextChunk --> AlignChunk["Align to file/section alignment"]
    AlignChunk --> MoreChunks{"More chunks?"}
    
    MoreChunks -->|Yes| Chunks
    MoreChunks -->|No| MoreSections{"More sections?"}
    MoreSections -->|Yes| AlignFile
    MoreSections -->|No| Done["Done"]
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:784-804](), [src/DotNet/Writer/ModuleWriter.cs:259]()

### Alignment Requirements

Different chunks have different alignment requirements:

| Chunk | Alignment | Constant |
|-------|-----------|----------|
| Constants | 8 bytes | `DEFAULT_CONSTANTS_ALIGNMENT` |
| Method bodies | 4 bytes | `DEFAULT_METHODBODIES_ALIGNMENT` |
| .NET resources | 4 bytes | `DEFAULT_NETRESOURCES_ALIGNMENT` |
| Metadata | 4 bytes | `DEFAULT_METADATA_ALIGNMENT` |
| Win32 resources | 8 bytes | `DEFAULT_WIN32_RESOURCES_ALIGNMENT` |
| Strong name signature | 4 bytes | `DEFAULT_STRONGNAMESIG_ALIGNMENT` |
| COR20 header | 4 bytes | `DEFAULT_COR20HEADER_ALIGNMENT` |
| Debug directory | 4 bytes | `DebugDirectory.DEFAULT_DEBUGDIRECTORY_ALIGNMENT` |

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:540-553]()

### File vs Virtual Alignment

PE files have two different alignment values:
- **File Alignment** - Alignment of data on disk (typically 0x200 = 512 bytes)
- **Section Alignment** - Alignment of sections in memory (typically 0x2000 = 8192 bytes)

File length and virtual size can differ for each chunk. After a chunk is written, both offsets are aligned:
```csharp
offset += chunk.GetFileLength();
rva += chunk.GetVirtualSize();
offset = offset.AlignUp(fileAlignment);
rva = rva.AlignUp(sectionAlignment);
```

This ensures proper alignment for the next chunk/section.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:798-803]()

---

## Strong Name Signing

Strong name signing computes a cryptographic signature over the entire PE file and writes it to the reserved strong name signature space. This provides assembly identity and tamper protection.

### Signing Process

```mermaid
sequenceDiagram
    participant Writer as ModuleWriter
    participant Chunks as Chunks
    participant SNSig as StrongNameSignature
    participant Signer as StrongNameSigner
    
    Writer->>Writer: 1. CreateStrongNameSignature()
    Note over Writer: Allocates signature space based on key size
    
    Writer->>Chunks: 2. Write all chunks to stream
    Note over Chunks: Signature space filled with zeros
    
    Writer->>Signer: 3. StrongNameSign(snSigOffset)
    Signer->>Signer: Hash entire file except signature
    Signer->>Signer: Sign hash with private key
    Signer->>SNSig: Write signature at offset
    Note over SNSig: Signature now contains actual bytes
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:723-736](), [src/DotNet/Writer/ModuleWriterBase.cs:829-835](), [src/DotNet/Writer/ModuleWriter.cs:270-273]()

### Strong Name Signature Calculation

The `StrongNameSignature` class reserves space during chunk creation. The size is determined by:

1. **Delay signing**: Use public key size minus 0x20 (RSAPUBKEY header), minimum 0x80
2. **Full signing**: Use the signature size from `StrongNameKey.SignatureSize`
3. **Public key in assembly**: Use public key size minus 0x20, minimum 0x80
4. **StrongNameSigned flag set**: Reserve 0x80 bytes

The signature is written by `StrongNameSigner.WriteSignature()` which:
1. Hashes the entire PE file, skipping the signature region and checksum field
2. Signs the hash with the private key
3. Writes the signature to the reserved location

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:723-736](), [src/DotNet/Writer/ModuleWriterBase.cs:832-834]()

### ComImageFlags.StrongNameSigned

The `ComImageFlags.StrongNameSigned` flag in the COR20 header indicates whether the assembly is strong name signed. dnlib automatically manages this flag:

- Set if `StrongNameKey` is provided (full signing)
- Set if `StrongNamePublicKey` is provided without `StrongNameKey` (delay signing, but flag is cleared)
- Set if the original assembly was signed

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:372-373](), [src/DotNet/Writer/ModuleWriterBase.cs:691-697]()

---

## PE Checksum Calculation

The PE checksum is an optional 32-bit checksum stored in the optional header. It's calculated over the entire PE file and is required for kernel-mode drivers. For user-mode applications, it's optional but recommended.

### Checksum Algorithm

The checksum algorithm is a simple 16-bit checksum with carry:

```mermaid
flowchart TD
    Start["Start: checksum = 0"]
    Read["Read 2 bytes as uint16"]
    Add["checksum += uint16_value"]
    Fold["checksum = uint16 + (checksum >> 16)"]
    More{"More bytes?"}
    Final["checksum += file_length"]
    Done["checksum = low32 + high32"]
    
    Start --> Read
    Read --> Add
    Add --> Fold
    Fold --> More
    More -->|Yes| Read
    More -->|No, skip checksum field| Final
    Final --> Done
```

Implementation details:
1. Read the file in chunks, processing 2 bytes at a time
2. Skip the 4-byte checksum field itself (don't include it in calculation)
3. Add each 16-bit value to the running checksum
4. Fold the upper 16 bits into the lower 16 bits after each addition
5. After processing all bytes, add the file length to the checksum
6. Return the final value as a 32-bit checksum

**Sources:** [src/PE/PEExtensions.cs:18-29](), [src/PE/PEExtensions.cs:31-46]()

### Writing the Checksum

The checksum is written after all other data:

```mermaid
sequenceDiagram
    participant Writer as ModuleWriter
    participant Stream as Output Stream
    participant PE as PEHeaders
    
    Writer->>Writer: WriteChunks() to stream
    Note over Writer: Checksum field is zero
    
    Writer->>PE: WriteCheckSum(writer, imageLength)
    PE->>Stream: Seek to start
    PE->>Stream: CalculatePECheckSum(length, checksumOffset)
    Note over Stream: Reads entire file, skips checksum field
    PE->>Stream: Seek to checksum offset
    PE->>Stream: Write calculated checksum
```

The checksum is only written if `ModuleWriterOptions.AddCheckSum` is true. By default, it's enabled if the original module had a non-zero checksum.

**Sources:** [src/DotNet/Writer/PEHeaders.cs:461-469](), [src/DotNet/Writer/ModuleWriter.cs:275-278](), [src/DotNet/Writer/ModuleWriterBase.cs:420]()

---

## Section Size Calculation

The `SectionSizes` class calculates various size fields for the PE optional header. These values describe the layout of code and data sections.

```mermaid
graph TD
    SectionSizes["SectionSizes"]
    
    SectionSizes --> SizeOfCode["SizeOfCode<br/>Sum of CODE sections"]
    SectionSizes --> SizeOfInitdData["SizeOfInitializedData<br/>Sum of INITIALIZED_DATA sections"]
    SectionSizes --> SizeOfUninitdData["SizeOfUninitializedData<br/>Sum of UNINITIALIZED_DATA sections"]
    SectionSizes --> BaseOfCode["BaseOfCode<br/>RVA of first CODE section"]
    SectionSizes --> BaseOfData["BaseOfData<br/>RVA of first DATA section"]
    SectionSizes --> SizeOfImage["SizeOfImage<br/>Virtual size of entire image"]
    SectionSizes --> SizeOfHeaders["SizeOfHeaders<br/>Size before first section"]
```

Key calculations:
- `SizeOfCode` - Sum of virtual sizes of sections with `IMAGE_SCN_CNT_CODE` characteristic
- `SizeOfInitializedData` - Sum of virtual sizes of sections with `IMAGE_SCN_CNT_INITIALIZED_DATA`
- `BaseOfCode` - RVA of the first section with `IMAGE_SCN_CNT_CODE`
- `BaseOfData` - RVA of the first section with `IMAGE_SCN_CNT_INITIALIZED_DATA` (32-bit only)
- `SizeOfImage` - Total virtual size of all sections, aligned to section alignment
- `SizeOfHeaders` - Size of headers (DOS, PE, optional, section headers) aligned to file alignment

**Sources:** [src/DotNet/Writer/PEHeaders.cs:359](), [src/DotNet/Writer/PEHeaders.cs:331-337]()

---

## Native Module Writer Considerations

`NativeModuleWriter` handles mixed-mode (C++/CLI) assemblies differently. It reuses the original PE file structure and only updates specific parts. This is covered in detail in [Mixed-Mode and Native Modules](#8.4), but key differences include:

- Original PE sections are preserved
- Only metadata and certain chunks are rewritten
- Method bodies can be reused at their original locations
- Original file extra data can be preserved

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:204-503]()

---

# Page: PDB File Writing

# PDB File Writing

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
- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



This document covers how dnlib generates PDB (Program Database) files when writing .NET assemblies. PDB files contain debugging information including sequence points, local variables, and source file mappings. For information about reading PDB files, see [PDB Debugging Information](#8.2). For the overall module writing process, see [Module Writer Architecture](#7.1).

---

## Overview

PDB file writing is an optional feature of the module writing process. When enabled, dnlib can generate three types of PDB files:

1. **Windows PDB** - Traditional format used by .NET Framework, requires COM-based symbol writers
2. **Portable PDB** - Managed, cross-platform format stored as a separate file
3. **Embedded Portable PDB** - Portable PDB embedded directly in the PE file's debug directory

The PDB writing system integrates with the module writer pipeline and creates corresponding debug directory entries in the PE file that reference the PDB data.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:17-143]()

---

## PDB Writer Configuration

### PdbWriterOptions Flags

The `PdbWriterOptions` enum controls various aspects of PDB generation:

```csharp
[Flags]
public enum PdbWriterOptions {
    None                    = 0,
    NoDiaSymReader         = 0x00000001,  // Don't use Microsoft.DiaSymReader.Native
    NoOldDiaSymReader      = 0x00000002,  // Don't use diasymreader.dll
    Deterministic          = 0x00000004,  // Create deterministic PDB
    PdbChecksum            = 0x00000008,  // Hash PDB and add checksum entry
}
```

| Flag | Purpose |
|------|---------|
| `NoDiaSymReader` | Prevents using the Microsoft.DiaSymReader.Native NuGet package for Windows PDB writing |
| `NoOldDiaSymReader` | Prevents using the legacy diasymreader.dll shipped with .NET Framework |
| `Deterministic` | Creates a deterministic PDB file and adds `ImageDebugType.Reproducible` entry to PE |
| `PdbChecksum` | Hashes the PDB file and adds `ImageDebugType.PdbChecksum` entry to PE |

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:106-142]()

### Module Writer Properties

The `ModuleWriterOptionsBase` class exposes these PDB-related properties:

| Property | Type | Description |
|----------|------|-------------|
| `WritePdb` | `bool` | Enables PDB writing (default: `false`) |
| `PdbOptions` | `PdbWriterOptions` | Writer options flags |
| `PdbFileName` | `string` | Output PDB file name (null = use assembly name with .pdb extension) |
| `PdbFileNameInDebugDirectory` | `string` | Path stored in debug directory (null = use `PdbFileName`) |
| `PdbStream` | `Stream` | Custom stream to write PDB to instead of file |
| `GetPdbContentId` | `Func<Stream, uint, ContentId>` | Custom function to generate portable PDB content ID |
| `PdbChecksumAlgorithm` | `ChecksumAlgorithm` | Algorithm for PDB checksum (default: `SHA256`) |

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:305-348]()

---

## PDB Writing Pipeline

### Integration with Module Writer

PDB writing occurs during the module write process, between chunk calculation and strong name signing:

```mermaid
graph TD
    A["ModuleWriter.WriteFile()"] --> B["OnWriterEvent<br/>(BeginWritePdb)"]
    B --> C["WritePdbFile()"]
    C --> D["OnWriterEvent<br/>(EndWritePdb)"]
    D --> E["CalculateRvasAndFileOffsets()"]
    E --> F["WriteChunks()"]
    F --> G["StrongNameSign()"]
    G --> H["WriteCheckSum()"]
    
    C --> C1["Create PDB content"]
    C --> C2["Write to file/stream"]
    C --> C3["Update DebugDirectory"]
```

The PDB is written early in the pipeline (before RVA calculation) so that the debug directory can be properly sized and included in the PE file structure.

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:231-280](), [src/DotNet/Writer/NativeModuleWriter.cs:377-419]()

### Debug Directory Creation

The `DebugDirectory` chunk contains entries that reference debugging information:

```mermaid
graph LR
    subgraph "PE File"
        DD["DebugDirectory<br/>Chunk"]
    end
    
    subgraph "Debug Directory Entries"
        E1["CodeView Entry<br/>(PDB reference)"]
        E2["Reproducible Entry<br/>(deterministic)"]
        E3["PdbChecksum Entry<br/>(hash)"]
        E4["EmbeddedPortablePdb Entry<br/>(embedded data)"]
    end
    
    subgraph "External File"
        PDB["PDB File<br/>(Windows or Portable)"]
    end
    
    DD --> E1
    DD --> E2
    DD --> E3
    DD --> E4
    
    E1 -.references.-> PDB
    E4 -.contains.-> PPDB["Compressed<br/>Portable PDB"]
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:569-571]()

---

## Content ID and Timestamps

### Portable PDB Content ID

Portable PDBs use a content ID consisting of a GUID and timestamp for matching with PE files:

```csharp
public readonly struct ContentId {
    public readonly Guid Guid;
    public readonly uint Timestamp;
}
```

The content ID is used to verify that a PDB file matches the corresponding PE file. When creating a portable PDB:

1. **Default behavior**: A timestamp-based GUID is generated
2. **Deterministic mode**: The GUID is derived from a hash of the PDB content with timestamp zeroed
3. **Custom function**: `GetPdbContentId` can provide a custom implementation

The `GetPdbContentId` function receives:
- The PDB stream with the ID field zeroed out
- A default timestamp value

This allows for custom content ID generation strategies while maintaining the deterministic build contract.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:70-93](), [src/DotNet/Writer/ModuleWriterBase.cs:336-340]()

---

## Deterministic Builds

### Reproducible Flag

When `PdbWriterOptions.Deterministic` is set:

1. An `ImageDebugType.Reproducible` entry is added to the debug directory
2. The PDB content ID is generated deterministically (hash-based rather than timestamp-based)
3. Timestamps in the PDB are zeroed or based on content hashes

This ensures that building the same source code twice produces byte-identical output, critical for build verification and reproducible builds.

### PDB Checksum

When `PdbWriterOptions.PdbChecksum` is set:

1. The PDB file is hashed using the specified algorithm (default: SHA256)
2. An `ImageDebugType.PdbChecksum` entry is added to the debug directory
3. The entry contains the algorithm name and hash value

The checksum allows verifying PDB file integrity without requiring signature verification.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:130-141](), [src/DotNet/Writer/ModuleWriterBase.cs:422-427]()

---

## PDB File Types and Writers

### Windows PDB

Windows PDB files use a proprietary binary format that requires COM-based symbol writers:

1. **Microsoft.DiaSymReader.Native** (NuGet package) - Updated implementation
2. **diasymreader.dll** - Legacy implementation shipped with .NET Framework

dnlib attempts to use these writers in order unless disabled by `PdbWriterOptions` flags. Windows PDBs can only be written on Windows platforms.

### Portable PDB

Portable PDB files use a managed format based on ECMA-335 metadata. They:

- Are cross-platform and don't require COM interop
- Use the same metadata table structure as PE files
- Can be embedded in the PE file
- Support deterministic builds natively

### Embedded Portable PDB

Embedded portable PDB data is:

1. Compressed using DEFLATE
2. Stored in an `ImageDebugType.EmbeddedPortablePdb` debug directory entry
3. Decompressed at runtime by debuggers

This eliminates the need for separate PDB files in deployment scenarios.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:113-127]()

---

## Configuration Examples

### Basic PDB Writing

```csharp
var options = new ModuleWriterOptions(module) {
    WritePdb = true,
    PdbFileName = "output.pdb"
};
module.Write("output.dll", options);
```

### Deterministic Build with PDB Checksum

```csharp
var options = new ModuleWriterOptions(module) {
    WritePdb = true,
    PdbOptions = PdbWriterOptions.Deterministic | PdbWriterOptions.PdbChecksum,
    PdbChecksumAlgorithm = ChecksumAlgorithm.SHA256
};
module.Write("output.dll", options);
```

### Custom PDB Stream

```csharp
using var pdbStream = new MemoryStream();
var options = new ModuleWriterOptions(module) {
    WritePdb = true,
    PdbFileName = "myassembly.pdb",  // Name for debug directory
    PdbStream = pdbStream              // Actual output stream
};
module.Write("output.dll", options);
// pdbStream now contains the PDB data
```

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:305-348]()

---

## Debug Directory Structure

### Debug Directory Entries

The debug directory contains multiple entries of different types:

```mermaid
graph TB
    subgraph "DebugDirectory Chunk"
        DDChunk["DebugDirectory"]
    end
    
    subgraph "Entry Types"
        CV["CodeView<br/>Type=2"]
        RP["Reproducible<br/>Type=16"]
        PC["PdbChecksum<br/>Type=19"]
        EP["EmbeddedPortablePdb<br/>Type=17"]
    end
    
    subgraph "Entry Data"
        CVD["GUID + Age<br/>+ PDB Path"]
        RPD["(no data)"]
        PCD["Algorithm Name<br/>+ Hash Bytes"]
        EPD["Compressed<br/>PDB Stream"]
    end
    
    DDChunk --> CV
    DDChunk --> RP
    DDChunk --> PC
    DDChunk --> EP
    
    CV --> CVD
    RP --> RPD
    PC --> PCD
    EP --> EPD
```

| Entry Type | ImageDebugType | Purpose |
|------------|----------------|---------|
| CodeView | 2 | References external PDB file (Windows or Portable) |
| Reproducible | 16 | Indicates deterministic build |
| PdbChecksum | 19 | Contains PDB file hash |
| EmbeddedPortablePdb | 17 | Contains compressed portable PDB data |

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:453-460](), [src/DotNet/Writer/ModuleWriterBase.cs:422-427]()

---

## Preserving Original PDB Settings

When reading an existing module, dnlib can detect and preserve PDB-related settings:

```mermaid
graph LR
    A["Original Module<br/>(ModuleDefMD)"] --> B["Read Debug Directory"]
    B --> C["Detect Reproducible"]
    B --> D["Detect PdbChecksum"]
    B --> E["Extract Algorithm"]
    
    C --> F["PdbOptions |=<br/>Deterministic"]
    D --> G["PdbOptions |=<br/>PdbChecksum"]
    E --> H["PdbChecksumAlgorithm<br/>= detected"]
    
    F --> I["ModuleWriterOptions"]
    G --> I
    H --> I
```

The `ModuleWriterOptionsBase` constructor automatically:

1. Checks for `ImageDebugType.Reproducible` entry → sets `Deterministic` flag
2. Checks for `ImageDebugType.PdbChecksum` entry → sets `PdbChecksum` flag
3. Extracts the checksum algorithm from the entry data

This ensures that re-writing a module preserves its original PDB characteristics.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:422-429](), [src/DotNet/Writer/ModuleWriterBase.cs:462-490]()

---

## PDB Checksum Algorithm Detection

The `TryGetPdbChecksumAlgorithm` method parses the PdbChecksum debug directory entry:

```
Entry Structure:
+------------------+
| Algorithm Name   | (null-terminated UTF-8)
+------------------+
| Hash Bytes       | (length determined by algorithm)
+------------------+
```

Supported algorithms include:
- SHA1 (20 bytes)
- SHA256 (32 bytes)
- SHA384 (48 bytes)
- SHA512 (64 bytes)

The algorithm name is matched against known values, and the hash size is validated to ensure the entry is well-formed.

**Sources:** [src/DotNet/Writer/ModuleWriterBase.cs:462-490]()

---

## PDB Writing Events

The module writer raises events during PDB writing:

| Event | When Raised |
|-------|-------------|
| `BeginWritePdb` | Before PDB generation starts |
| `EndWritePdb` | After PDB generation completes |

These events allow listeners to:
- Modify PDB settings before writing
- Inspect generated PDB data
- Perform custom post-processing

**Sources:** [src/DotNet/Writer/ModuleWriter.cs:236-238](), [src/DotNet/Writer/NativeModuleWriter.cs:380-382]()

---

## Native Module Writer Considerations

The `NativeModuleWriter` handles mixed-mode assemblies differently:

- Native method bodies must preserve their original locations
- PDB generation must account for reused method RVAs
- Debug information for native code is preserved from the original module

When `OptimizeImageSize` is enabled, the native module writer attempts to reuse the original debug directory location if possible.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:377-419]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/Pdb/Dss/ReaderMetaDataImport.cs](src/DotNet/Pdb/Dss/ReaderMetaDataImport.cs)
- [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs](src/DotNet/Pdb/Dss/SymbolScopeImpl.cs)
- [src/DotNet/Pdb/Symbols/SymbolVariable.cs](src/DotNet/Pdb/Symbols/SymbolVariable.cs)
- [src/DotNet/Resource.cs](src/DotNet/Resource.cs)
- [src/DotNet/Writer/DataReaderChunk.cs](src/DotNet/Writer/DataReaderChunk.cs)

</details>



This section covers specialized features of dnlib that extend beyond basic module loading, type inspection, and assembly writing. These topics include .NET resources, PDB debugging information, CIL instruction manipulation, and support for mixed-mode (C++/CLI) assemblies. These features are essential for tools that perform deep analysis, obfuscation/deobfuscation, or advanced code generation.

For information about basic assembly reading, see [Reading Assemblies](#3). For module writing fundamentals, see [Writing Assemblies](#7). For type system basics, see [Type System](#5).

---

## Overview of Advanced Features

The following diagram shows how the advanced subsystems relate to the core dnlib architecture:

```mermaid
graph TB
    subgraph "Core Module"
        ModuleDef["ModuleDef<br/>Module Definition"]
        TypeDef["TypeDef<br/>Type Definition"]
        MethodDef["MethodDef<br/>Method Definition"]
    end
    
    subgraph "Resources System"
        Resources["ModuleDef.Resources<br/>IList&lt;Resource&gt;"]
        EmbeddedResource["EmbeddedResource<br/>byte[] data"]
        AssemblyLinkedResource["AssemblyLinkedResource<br/>AssemblyRef"]
        LinkedResource["LinkedResource<br/>FileDef"]
    end
    
    subgraph "PDB System"
        PdbState["ModuleDef.PdbState<br/>Symbol Information"]
        SymbolMethod["MethodDef.SymbolMethod<br/>Scopes, Variables"]
        SequencePoint["Instruction.SequencePoint<br/>Source mapping"]
        CustomDebugInfo["PdbCustomDebugInfo<br/>Extended info"]
    end
    
    subgraph "CIL Instructions"
        CilBody["MethodDef.CilBody<br/>Instructions"]
        Instruction["Instruction<br/>OpCode + Operand"]
        OpCode["OpCode<br/>Operation"]
        InstructionFactory["Instruction.Create<br/>Factory methods"]
    end
    
    subgraph "Mixed-Mode Support"
        IsILOnly["ModuleDef.IsILOnly<br/>bool"]
        NativeWriter["NativeModuleWriter<br/>C++/CLI support"]
        VTableFixups["VTableFixups<br/>Native code"]
    end
    
    ModuleDef --> Resources
    ModuleDef --> PdbState
    ModuleDef --> IsILOnly
    
    Resources --> EmbeddedResource
    Resources --> AssemblyLinkedResource
    Resources --> LinkedResource
    
    TypeDef --> MethodDef
    MethodDef --> CilBody
    MethodDef --> SymbolMethod
    
    CilBody --> Instruction
    Instruction --> OpCode
    Instruction --> SequencePoint
    
    PdbState --> SymbolMethod
    SymbolMethod --> CustomDebugInfo
    
    IsILOnly --> NativeWriter
    NativeWriter --> VTableFixups
    
    InstructionFactory -.creates.-> Instruction
```

**Sources:** [src/DotNet/Resource.cs](), [src/DotNet/Emit/Instruction.cs](), [README.md:82-227]()

---

## Resource Management

dnlib supports three types of .NET resources, all inheriting from the `Resource` base class:

| Resource Type | Class | Description | Storage |
|---------------|-------|-------------|---------|
| **Embedded** | `EmbeddedResource` | Data embedded in the PE file | `byte[]` or `DataReaderFactory` |
| **Assembly Linked** | `AssemblyLinkedResource` | Reference to external assembly | `AssemblyRef` |
| **Linked** | `LinkedResource` | Reference to external file | `FileDef` |

The following diagram shows the resource class hierarchy and how resources are accessed:

```mermaid
graph TB
    Resource["Resource<br/>abstract base"]
    
    EmbeddedResource["EmbeddedResource<br/>most common"]
    AssemblyLinkedResource["AssemblyLinkedResource<br/>external assembly ref"]
    LinkedResource["LinkedResource<br/>file on disk"]
    
    ModuleDef["ModuleDef"]
    ResourcesList["ModuleDef.Resources<br/>IList&lt;Resource&gt;"]
    
    DataReaderFactory["DataReaderFactory<br/>data source"]
    AssemblyRef["AssemblyRef<br/>assembly reference"]
    FileDef["FileDef<br/>file definition"]
    
    Resource --> EmbeddedResource
    Resource --> AssemblyLinkedResource
    Resource --> LinkedResource
    
    ModuleDef --> ResourcesList
    ResourcesList --> Resource
    
    EmbeddedResource --> DataReaderFactory
    AssemblyLinkedResource --> AssemblyRef
    LinkedResource --> FileDef
    
    EmbeddedResource -.CreateReader.-> DataReader["DataReader<br/>read bytes"]
```

### Key Classes

- **`Resource`** [src/DotNet/Resource.cs:34-149]() - Base class with `Name`, `Attributes` (visibility), and custom attributes
- **`EmbeddedResource`** [src/DotNet/Resource.cs:154-200]() - Contains embedded data, provides `CreateReader()` method
- **`AssemblyLinkedResource`** [src/DotNet/Resource.cs:240-265]() - References resource in another assembly via `Assembly` property
- **`LinkedResource`** [src/DotNet/Resource.cs:300-338]() - References external file via `File` property

For detailed information about resource manipulation, see [Resources](#8.1).

**Sources:** [src/DotNet/Resource.cs:1-370](), [README.md:376-386]()

---

## PDB Debugging Information

dnlib supports three PDB formats: Windows PDB, Portable PDB, and Embedded Portable PDB. The PDB system provides source-to-IL mapping, local variable names, and custom debug information.

```mermaid
graph TB
    subgraph "PDB Loading"
        ModuleDefMD["ModuleDefMD.Load"]
        ModuleCreationOptions["ModuleCreationOptions<br/>PDB options"]
        PdbFileOrData["PdbFileOrData<br/>path/byte[]/DataReaderFactory"]
        TryToLoadPdbFromDisk["TryToLoadPdbFromDisk<br/>default: true"]
    end
    
    subgraph "PDB State"
        PdbState["ModuleDef.PdbState<br/>loaded PDB info"]
        SymbolReader["SymbolReader<br/>backend reader"]
        PdbFileKind["PdbFileKind<br/>Windows/Portable/Embedded"]
    end
    
    subgraph "Method Debug Info"
        MethodDef["MethodDef"]
        SymbolMethod["SymbolMethod<br/>scopes, variables"]
        SymbolScope["SymbolScope<br/>code region"]
        SymbolVariable["SymbolVariable<br/>local name, index"]
        SequencePoints["Instruction.SequencePoint<br/>source line mapping"]
    end
    
    subgraph "Custom Debug Info"
        CustomDebugInfos["PdbCustomDebugInfo[]<br/>various subtypes"]
        AsyncMethodSteppingInfo["AsyncMethodSteppingInfo"]
        StateMachineHoistedLocalScopes["StateMachineHoistedLocalScopes"]
        PdbConstant["PdbConstant<br/>const values"]
    end
    
    ModuleDefMD --> ModuleCreationOptions
    ModuleCreationOptions --> PdbFileOrData
    ModuleCreationOptions --> TryToLoadPdbFromDisk
    
    ModuleDefMD --> PdbState
    PdbState --> SymbolReader
    PdbState --> PdbFileKind
    
    MethodDef --> SymbolMethod
    SymbolMethod --> SymbolScope
    SymbolScope --> SymbolVariable
    SymbolMethod --> SequencePoints
    
    SymbolScope --> CustomDebugInfos
    CustomDebugInfos --> AsyncMethodSteppingInfo
    CustomDebugInfos --> StateMachineHoistedLocalScopes
    SymbolScope --> PdbConstant
```

### Key Classes

- **`PdbState`** - Attached to `ModuleDef`, contains loaded PDB information
- **`SymbolMethod`** - Method-level debug information accessible via `MethodDef` properties
- **`SymbolScope`** [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs:9-136]() - Represents code region with `StartOffset`, `EndOffset`, local variables
- **`SymbolVariable`** [src/DotNet/Pdb/Symbols/SymbolVariable.cs:7-28]() - Local variable debug info with `Name`, `Index`, `Attributes`
- **`SequencePoint`** - Source-to-IL mapping attached to `Instruction` instances
- **`ModuleCreationOptions`** [src/DotNet/ModuleCreationOptions.cs:10-79]() - Configure PDB loading via `PdbOptions`, `PdbFileOrData`, `TryToLoadPdbFromDisk`

### PDB Format Support

```mermaid
graph LR
    WindowsPDB["Windows PDB<br/>.pdb file<br/>Windows only for writing"]
    PortablePDB["Portable PDB<br/>.pdb file<br/>cross-platform"]
    EmbeddedPDB["Embedded Portable PDB<br/>in PE file<br/>cross-platform"]
    
    dnlib["dnlib"]
    
    dnlib -.read/write.-> WindowsPDB
    dnlib -.read/write.-> PortablePDB
    dnlib -.read/write.-> EmbeddedPDB
    
    WindowsPDB -.requires.-> DiaSymReader["DiaSymReader<br/>Microsoft.DiaSymReader.Native"]
```

For detailed information about PDB loading, writing, and manipulation, see [PDB Debugging Information](#8.2).

**Sources:** [src/DotNet/ModuleCreationOptions.cs:1-96](), [src/DotNet/Pdb/Symbols/SymbolVariable.cs:1-29](), [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs:1-137](), [README.md:82-112]()

---

## CIL Instruction Manipulation

The `Instruction` class represents a single CIL instruction with its opcode and operand. dnlib provides extensive support for creating, modifying, and analyzing IL instructions.

```mermaid
graph TB
    subgraph "Instruction Structure"
        Instruction["Instruction"]
        OpCode["OpCode<br/>operation"]
        Operand["Operand<br/>object"]
        Offset["Offset<br/>uint"]
        SequencePoint["SequencePoint<br/>debug info"]
    end
    
    subgraph "Factory Methods"
        Create["Instruction.Create()"]
        CreateLdcI4["Instruction.CreateLdcI4()"]
        CreateNoOperand["Create(OpCode)"]
        CreateWithType["Create(OpCode, ITypeDefOrRef)"]
        CreateWithMethod["Create(OpCode, IMethod)"]
        CreateWithField["Create(OpCode, IField)"]
        CreateWithString["Create(OpCode, string)"]
        CreateWithBranch["Create(OpCode, Instruction)"]
    end
    
    subgraph "Analysis Methods"
        GetSize["GetSize()<br/>byte length"]
        UpdateStack["UpdateStack()<br/>stack effects"]
        CalculateStackUsage["CalculateStackUsage()<br/>pushes/pops"]
        IsLdcI4["IsLdcI4()<br/>constant check"]
        GetLdcI4Value["GetLdcI4Value()<br/>get constant"]
        IsConditionalBranch["IsConditionalBranch()"]
    end
    
    subgraph "Operand Types"
        PrimitiveOperand["int, long, float, double"]
        TypeOperand["ITypeDefOrRef"]
        MethodOperand["IMethod"]
        FieldOperand["IField"]
        StringOperand["string"]
        BranchOperand["Instruction"]
        SwitchOperand["IList&lt;Instruction&gt;"]
        LocalOperand["Local"]
        ParameterOperand["Parameter"]
    end
    
    Instruction --> OpCode
    Instruction --> Operand
    Instruction --> Offset
    Instruction --> SequencePoint
    
    Create --> CreateLdcI4
    Create --> CreateNoOperand
    Create --> CreateWithType
    Create --> CreateWithMethod
    Create --> CreateWithField
    Create --> CreateWithString
    Create --> CreateWithBranch
    
    Instruction --> GetSize
    Instruction --> UpdateStack
    Instruction --> CalculateStackUsage
    Instruction --> IsLdcI4
    Instruction --> GetLdcI4Value
    Instruction --> IsConditionalBranch
    
    Operand -.can be.-> PrimitiveOperand
    Operand -.can be.-> TypeOperand
    Operand -.can be.-> MethodOperand
    Operand -.can be.-> FieldOperand
    Operand -.can be.-> StringOperand
    Operand -.can be.-> BranchOperand
    Operand -.can be.-> SwitchOperand
    Operand -.can be.-> LocalOperand
    Operand -.can be.-> ParameterOperand
```

### Key Features

**Instruction Creation** [src/DotNet/Emit/Instruction.cs:59-275]()
- Static `Create()` factory methods for each operand type
- `CreateLdcI4()` [src/DotNet/Emit/Instruction.cs:282-298]() optimizes integer constants to use short forms

**Stack Analysis** [src/DotNet/Emit/Instruction.cs:343-488]()
- `GetSize()` [src/DotNet/Emit/Instruction.cs:304-339]() returns instruction byte length
- `UpdateStack()` [src/DotNet/Emit/Instruction.cs:347-361]() updates stack size tracker
- `CalculateStackUsage()` [src/DotNet/Emit/Instruction.cs:378-414]() computes pushes and pops

**Instruction Queries** [src/DotNet/Emit/Instruction.cs:491-656]()
- `IsLdcI4()`, `GetLdcI4Value()` - integer constant instructions
- `IsLdarg()`, `IsLdloc()`, `IsStarg()`, `IsStloc()` - variable access
- `IsConditionalBranch()`, `IsBr()`, `IsLeave()` - control flow

### Operand Type Table

| Operand Type | Create Method | Example OpCodes |
|--------------|---------------|-----------------|
| None | `Create(OpCode)` | `nop`, `ret`, `ldnull` |
| Integer | `Create(OpCode, int)` | `ldc.i4` |
| Type | `Create(OpCode, ITypeDefOrRef)` | `newobj`, `castclass`, `isinst` |
| Method | `Create(OpCode, IMethod)` | `call`, `callvirt`, `newobj` |
| Field | `Create(OpCode, IField)` | `ldfld`, `stfld`, `ldsfld` |
| String | `Create(OpCode, string)` | `ldstr` |
| Branch | `Create(OpCode, Instruction)` | `br`, `brtrue`, `beq` |
| Local | `Create(OpCode, Local)` | `ldloc`, `stloc` |
| Parameter | `Create(OpCode, Parameter)` | `ldarg`, `starg` |

For detailed information about IL instruction manipulation, see [CIL Instructions](#8.3).

**Sources:** [src/DotNet/Emit/Instruction.cs:1-828](), [README.md:392-396]()

---

## Mixed-Mode and Native Module Support

Mixed-mode assemblies contain both managed IL code and native machine code, typically created by C++/CLI compilers. dnlib provides `NativeModuleWriter` to handle these assemblies correctly.

```mermaid
graph TB
    subgraph "Detection"
        ModuleDef["ModuleDef"]
        IsILOnly["IsILOnly<br/>bool property"]
        DecisionCheck{{"IsILOnly?"}}
    end
    
    subgraph "IL-Only Path"
        ModuleWriter["ModuleWriter<br/>standard writer"]
        Write["module.Write()"]
    end
    
    subgraph "Mixed-Mode Path"
        NativeModuleWriter["NativeModuleWriter<br/>preserves native code"]
        NativeWrite["module.NativeWrite()"]
        VTableFixups["VTableFixups<br/>COM interop"]
        NativeData["Native Code Sections<br/>preserved from original"]
    end
    
    subgraph "PE Structure"
        ILSection[".text section<br/>IL code"]
        NativeSection["Native sections<br/>machine code"]
        DataSection[".data, .rdata<br/>native data"]
    end
    
    ModuleDef --> IsILOnly
    IsILOnly --> DecisionCheck
    
    DecisionCheck -->|true| ModuleWriter
    DecisionCheck -->|false| NativeModuleWriter
    
    ModuleWriter --> Write
    NativeModuleWriter --> NativeWrite
    
    NativeModuleWriter --> VTableFixups
    NativeModuleWriter --> NativeData
    
    Write --> ILSection
    NativeWrite --> ILSection
    NativeWrite --> NativeSection
    NativeWrite --> DataSection
```

### Key Concepts

**Detection** [README.md:69-80]()
```
if (module.IsILOnly) {
    // Pure managed assembly (C#, VB)
    module.Write("output.dll");
}
else {
    // Mixed-mode assembly (C++/CLI)
    module.NativeWrite("output.dll");
}
```

**NativeModuleWriter Features**
- Preserves native code sections from original PE file
- Handles VTable fixups for COM interop
- Maintains correct PE section alignment
- Supports C++/CLI method exports

**VTable Fixups**
- Required for C++/CLI virtual method dispatch
- Maps managed methods to native function pointers
- Enables COM interop scenarios

### Mixed-Mode Characteristics

| Feature | IL-Only Assembly | Mixed-Mode Assembly |
|---------|------------------|---------------------|
| Programming Language | C#, VB.NET, F# | C++/CLI |
| Native Code | No | Yes |
| Writer Class | `ModuleWriter` | `NativeModuleWriter` |
| Detection | `IsILOnly == true` | `IsILOnly == false` |
| PE Sections | Minimal | Multiple native sections |

For detailed information about mixed-mode assemblies and native module writing, see [Mixed-Mode and Native Modules](#8.4).

**Sources:** [README.md:63-80]()

---

## Additional Advanced Features

Beyond the four main subsystems, dnlib supports several other advanced features:

### Strong Name Signing

dnlib can strong name sign assemblies during writing:

```mermaid
graph LR
    Module["ModuleDef"]
    Options["ModuleWriterOptions"]
    StrongNameKey["StrongNameKey<br/>.snk file"]
    
    InitMethod["InitializeStrongNameSigning()"]
    EnhancedMethod["InitializeEnhancedStrongNameSigning()"]
    
    Write["module.Write()"]
    SignedAssembly["Signed Assembly<br/>.dll/.exe"]
    
    Module --> Options
    StrongNameKey --> InitMethod
    InitMethod --> Options
    StrongNameKey --> EnhancedMethod
    EnhancedMethod --> Options
    
    Options --> Write
    Write --> SignedAssembly
```

**Features:**
- Standard strong name signing via `InitializeStrongNameSigning()` [README.md:113-135]()
- Enhanced strong name signing (SHA-256) via `InitializeEnhancedStrongNameSigning()` [README.md:137-187]()
- Key migration support for compatibility

**Sources:** [README.md:113-187]()

### DllExport (Managed Method Exporting)

dnlib supports exporting managed methods as native functions callable from unmanaged code:

```mermaid
graph TB
    MethodDef["MethodDef"]
    ExportInfo["ExportInfo<br/>export metadata"]
    CallingConvention["CModOptSig<br/>CallConvCdecl/StdCall"]
    
    ModuleWriterOptions["ModuleWriterOptions"]
    PEHeaders["PEHeadersOptions"]
    Cor20Headers["Cor20HeaderOptions"]
    
    Requirements["Requirements:<br/>- Platform: x86/x64/ARM<br/>- Clear IL Only flag<br/>- DLL (not EXE)<br/>- Max 65536 exports"]
    
    ExportedDLL["Exported DLL<br/>callable from native code"]
    
    MethodDef --> ExportInfo
    MethodDef --> CallingConvention
    
    ExportInfo --> ModuleWriterOptions
    PEHeaders --> ModuleWriterOptions
    Cor20Headers --> ModuleWriterOptions
    Requirements --> ModuleWriterOptions
    
    ModuleWriterOptions --> ExportedDLL
```

**Key Requirements** [README.md:207-211]()
- Platform must be x86, x64, IA-64, or ARM (not AnyCPU)
- `IL Only` flag must be cleared in COR20 header
- File must be DLL (not EXE)
- Maximum 65,536 exports (PE limitation)
- Calling convention specified via `CModOptSig` [README.md:199-205]()

**Sources:** [README.md:189-227]()

### Win32 Resources

Native Win32 resources are accessed via `ModuleDef.Win32Resources`:

```mermaid
graph LR
    ModuleDef["ModuleDef"]
    Win32Resources["Win32Resources<br/>native resources"]
    ResourceBlobs["Resource Blobs<br/>icon, manifest, version"]
    
    ModuleDef --> Win32Resources
    Win32Resources --> ResourceBlobs
```

- `Win32Resources` can be null or contain binary resource blobs
- dnlib does not parse resource structures, treats as opaque data
- Preserved during module read/write operations

**Sources:** [README.md:387-390]()

---

## Integration with Core Systems

The advanced features integrate with dnlib's core architecture:

```mermaid
graph TB
    subgraph "Read Pipeline"
        ModuleDefMD["ModuleDefMD.Load()"]
        Options["ModuleCreationOptions"]
        LoadPDB["Load PDB"]
        LoadResources["Load Resources"]
    end
    
    subgraph "In-Memory Model"
        Module["ModuleDef"]
        Resources["Resources[]"]
        PdbState["PdbState"]
        Methods["MethodDef"]
        Instructions["Instruction[]"]
    end
    
    subgraph "Write Pipeline"
        WriterOptions["ModuleWriterOptions"]
        Writer["ModuleWriter/NativeModuleWriter"]
        WritePDB["Write PDB"]
        WriteResources["Embed Resources"]
        SignAssembly["Strong Name Sign"]
    end
    
    ModuleDefMD --> Options
    Options --> LoadPDB
    Options --> LoadResources
    
    ModuleDefMD --> Module
    Module --> Resources
    Module --> PdbState
    Module --> Methods
    Methods --> Instructions
    
    Module --> WriterOptions
    WriterOptions --> Writer
    Writer --> WritePDB
    Writer --> WriteResources
    Writer --> SignAssembly
```

### Key Integration Points

1. **Loading** - `ModuleCreationOptions` configures PDB loading and runtime kind
2. **Manipulation** - Resources, instructions, and debug info are part of the in-memory model
3. **Writing** - `ModuleWriterOptions` controls PDB generation, signing, and export
4. **Resolution** - PDB types and instruction operands participate in type resolution

**Sources:** [src/DotNet/ModuleCreationOptions.cs:1-96](), [README.md:1-490]()

---

## Summary

The advanced features covered in this section enable sophisticated assembly manipulation:

| Feature | Primary Classes | Use Cases |
|---------|----------------|-----------|
| **Resources** | `EmbeddedResource`, `AssemblyLinkedResource`, `LinkedResource` | Embedding data, localization, resource extraction |
| **PDB Information** | `PdbState`, `SymbolMethod`, `SequencePoint` | Debugging, code coverage, obfuscation |
| **CIL Instructions** | `Instruction`, `OpCode` | Code generation, IL rewriting, optimization |
| **Mixed-Mode** | `NativeModuleWriter`, `VTableFixups` | C++/CLI assemblies, COM interop |
| **Strong Naming** | `StrongNameKey`, `ModuleWriterOptions` | Assembly signing, GAC deployment |
| **DllExport** | `ExportInfo`, `CModOptSig` | Exposing managed code to native |
| **Win32 Resources** | `Win32Resources` | Native resource preservation |

For detailed information on each subsystem:
- [Resources](#8.1)
- [PDB Debugging Information](#8.2)
- [CIL Instructions](#8.3)
- [Mixed-Mode and Native Modules](#8.4)

**Sources:** [README.md:1-490](), [src/DotNet/Resource.cs:1-370](), [src/DotNet/Emit/Instruction.cs:1-828](), [src/DotNet/ModuleCreationOptions.cs:1-96]()

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/Pdb/Dss/ReaderMetaDataImport.cs](src/DotNet/Pdb/Dss/ReaderMetaDataImport.cs)
- [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs](src/DotNet/Pdb/Dss/SymbolScopeImpl.cs)
- [src/DotNet/Pdb/Symbols/SymbolVariable.cs](src/DotNet/Pdb/Symbols/SymbolVariable.cs)
- [src/DotNet/Resource.cs](src/DotNet/Resource.cs)
- [src/DotNet/Writer/DataReaderChunk.cs](src/DotNet/Writer/DataReaderChunk.cs)

</details>



This document covers the .NET assembly manifest resource system in dnlib, which manages resources embedded in or referenced by .NET assemblies. Manifest resources include embedded data files (images, strings, XML files, etc.), references to resources in other assemblies, and links to external files.

**Note:** This page covers managed manifest resources that appear in the `ManifestResource` metadata table. For Win32 native resources (RT_VERSION, RT_ICON, etc.), see [7.3](#7.3).

---

## Overview

.NET assemblies can contain three types of manifest resources:

1. **Embedded Resources** - Binary data stored directly within the assembly (most common)
2. **Assembly-Linked Resources** - References to resources in other assemblies
3. **Linked Resources** - References to external files on disk

All resources are stored in the `ManifestResource` metadata table and exposed through the module's `Resources` collection. Each resource has a name, visibility attributes, and type-specific implementation details.

Sources: [src/DotNet/Resource.cs:1-369]()

---

## Resource Class Hierarchy

```mermaid
classDiagram
    class Resource {
        <<abstract>>
        +UTF8String Name
        +ManifestResourceAttributes Attributes
        +uint? Offset
        +ResourceType ResourceType*
        +CustomAttributeCollection CustomAttributes
        +IList~PdbCustomDebugInfo~ CustomDebugInfos
        +ManifestResourceAttributes Visibility
        +bool IsPublic
        +bool IsPrivate
    }
    
    class EmbeddedResource {
        +uint Length
        +CreateReader() DataReader
        -DataReaderFactory dataReaderFactory
        -uint resourceStartOffset
        -uint resourceLength
    }
    
    class AssemblyLinkedResource {
        +AssemblyRef Assembly
    }
    
    class LinkedResource {
        +FileDef File
        +byte[] Hash
        +UTF8String FileName
    }
    
    class IMDTokenProvider {
        <<interface>>
        +MDToken MDToken
        +uint Rid
    }
    
    class IHasCustomAttribute {
        <<interface>>
        +int HasCustomAttributeTag
        +CustomAttributeCollection CustomAttributes
    }
    
    class IHasCustomDebugInformation {
        <<interface>>
        +int HasCustomDebugInformationTag
        +IList~PdbCustomDebugInfo~ CustomDebugInfos
    }
    
    Resource ..|> IMDTokenProvider
    Resource ..|> IHasCustomAttribute
    Resource ..|> IHasCustomDebugInformation
    EmbeddedResource --|> Resource
    AssemblyLinkedResource --|> Resource
    LinkedResource --|> Resource
```

Sources: [src/DotNet/Resource.cs:34-149](), [src/DotNet/Resource.cs:154-200](), [src/DotNet/Resource.cs:240-265](), [src/DotNet/Resource.cs:300-338]()

---

## ResourceType Enum

The `ResourceType` enum identifies which concrete resource type a `Resource` instance represents:

| Value | Description | Concrete Class |
|-------|-------------|----------------|
| `Embedded` | Resource data embedded in assembly | `EmbeddedResource` |
| `AssemblyLinked` | Reference to resource in another assembly | `AssemblyLinkedResource` |
| `Linked` | Reference to external file | `LinkedResource` |

Sources: [src/DotNet/Resource.cs:14-29]()

---

## Resource Base Class

The abstract `Resource` class provides common properties for all resource types:

### Core Properties

```csharp
// Resource identification
UTF8String Name                    // Resource name (e.g., "MyApp.Resources.Icon.png")
ManifestResourceAttributes Attributes  // Visibility and other flags
uint? Offset                       // Offset in ManifestResource table
uint Rid                          // Row ID in ManifestResource table
MDToken MDToken                   // Metadata token (Table.ManifestResource)

// Resource type
ResourceType ResourceType          // Embedded, AssemblyLinked, or Linked
```

### Visibility

Resources have visibility attributes that control access:

```csharp
ManifestResourceAttributes Visibility  // Get/set visibility bits
bool IsPublic                         // True if Public visibility
bool IsPrivate                        // True if Private visibility
```

The visibility is stored in the `Attributes` field and accessed through the `Visibility` property, which masks out non-visibility bits using `ManifestResourceAttributes.VisibilityMask`.

### Metadata Integration

Resources implement `IMDTokenProvider`, `IHasCustomAttribute`, and `IHasCustomDebugInformation`:

- **Custom Attributes**: Accessible via `CustomAttributes` property (lazy-initialized)
- **Custom Debug Info**: Accessible via `CustomDebugInfos` property (lazy-initialized)
- **Thread Safety**: Both collections use `Interlocked.CompareExchange` for thread-safe initialization

Sources: [src/DotNet/Resource.cs:34-149]()

---

## EmbeddedResource

`EmbeddedResource` stores binary data directly within the assembly. This is the most common resource type, used for images, localized strings, XML configuration files, and other embedded content.

### Data Storage

```mermaid
graph TB
    EmbeddedResource["EmbeddedResource"]
    DataReaderFactory["DataReaderFactory"]
    DataReader["DataReader"]
    ResourceData["Resource Data<br/>(bytes in PE file)"]
    
    EmbeddedResource -->|"stores"| DataReaderFactory
    EmbeddedResource -->|"resourceStartOffset<br/>resourceLength"| DataReaderFactory
    DataReaderFactory -->|"CreateReader()"| DataReader
    DataReader -->|"reads from"| ResourceData
    
    EmbeddedResource -->|"uint Length"| ResourceData
```

### Creating an EmbeddedResource

**From byte array:**

```csharp
byte[] data = File.ReadAllBytes("icon.png");
var resource = new EmbeddedResource(
    "MyApp.Resources.Icon.png",
    data,
    ManifestResourceAttributes.Public
);
```

**From DataReaderFactory (advanced):**

```csharp
DataReaderFactory factory = ...;
var resource = new EmbeddedResource(
    "MyApp.Resources.Data.bin",
    factory,
    offset: 0,
    length: 4096,
    ManifestResourceAttributes.Private
);
```

### Reading Resource Data

The `CreateReader()` method returns a `DataReader` positioned at the resource data:

```csharp
EmbeddedResource resource = ...;
DataReader reader = resource.CreateReader();
byte[] allData = reader.ReadBytes(resource.Length);
```

The reader uses the stored `DataReaderFactory`, `resourceStartOffset`, and `resourceLength` to provide access to the exact resource data.

Sources: [src/DotNet/Resource.cs:154-200]()

---

## AssemblyLinkedResource

`AssemblyLinkedResource` represents a reference to a resource located in another assembly. The resource data itself is not stored in the current assembly; instead, a reference to the target assembly is stored.

### Properties

```csharp
AssemblyRef Assembly  // Reference to the assembly containing the resource
```

The `Assembly` property must not be null (enforced in constructor and setter).

### Usage Example

```csharp
AssemblyRef targetAssembly = ...;  // Reference to System.Resources.dll
var resource = new AssemblyLinkedResource(
    "System.Resources.Strings",
    targetAssembly,
    ManifestResourceAttributes.Public
);
```

### String Representation

```csharp
resource.ToString()
// Returns: "System.Resources.Strings - assembly: System.Resources, Version=4.0.0.0, ..."
```

Sources: [src/DotNet/Resource.cs:240-265]()

---

## LinkedResource

`LinkedResource` represents a reference to a resource stored in an external file. The resource data is not embedded in the assembly but exists as a separate file, referenced through a `FileDef` entry.

### Properties

```csharp
FileDef File        // File definition containing the resource
byte[] Hash        // Hash of the file contents
UTF8String FileName // Name of the file (from FileDef)
```

The `Hash` property is actually a shortcut to `File.HashValue`.

### Usage Example

```csharp
FileDef file = new FileDef("Resources.dat", ...);
file.HashValue = ComputeHash(fileContents);

var resource = new LinkedResource(
    "MyApp.ExternalData",
    file,
    ManifestResourceAttributes.Private
);
```

### String Representation

```csharp
resource.ToString()
// Returns: "MyApp.ExternalData - file: Resources.dat"
```

Sources: [src/DotNet/Resource.cs:300-338]()

---

## Reading Resources from Modules

When loading a module, resources are read from the `ManifestResource` metadata table. dnlib creates specialized `*MD` subclasses for resources loaded from metadata.

```mermaid
graph LR
    Module["ModuleDefMD"]
    ManifestResourceTable["ManifestResource<br/>Metadata Table"]
    Implementation["Implementation<br/>Column"]
    
    EmbeddedResourceMD["EmbeddedResourceMD"]
    AssemblyLinkedResourceMD["AssemblyLinkedResourceMD"]
    LinkedResourceMD["LinkedResourceMD"]
    
    ResourcesCollection["module.Resources"]
    
    Module -->|"reads"| ManifestResourceTable
    ManifestResourceTable -->|"checks"| Implementation
    
    Implementation -->|"Null/File<br/>(embedded)"| EmbeddedResourceMD
    Implementation -->|"AssemblyRef"| AssemblyLinkedResourceMD
    Implementation -->|"File"| LinkedResourceMD
    
    EmbeddedResourceMD --> ResourcesCollection
    AssemblyLinkedResourceMD --> ResourcesCollection
    LinkedResourceMD --> ResourcesCollection
```

### MD Subclasses

The `*MD` classes (e.g., `EmbeddedResourceMD`) differ from their base classes by:

1. **Lazy Custom Attribute Loading**: Custom attributes are read from metadata on-demand
2. **Lazy Debug Info Loading**: Debug information is loaded from PDB when accessed
3. **Original RID Tracking**: Store `origRid` to maintain metadata token information

All `*MD` classes implement `IMDTokenProviderMD`:

```csharp
interface IMDTokenProviderMD {
    uint OrigRid { get; }  // Original RID from metadata
}
```

### Custom Attribute Loading Pattern

```csharp
protected override void InitializeCustomAttributes() {
    var list = readerModule.Metadata.GetCustomAttributeRidList(Table.ManifestResource, origRid);
    var tmp = new CustomAttributeCollection(list.Count, list, 
        (list2, index) => readerModule.ReadCustomAttribute(list[index]));
    Interlocked.CompareExchange(ref customAttributes, tmp, null);
}
```

This pattern is used by all three `*MD` classes for thread-safe lazy initialization.

Sources: [src/DotNet/Resource.cs:202-235](), [src/DotNet/Resource.cs:267-295](), [src/DotNet/Resource.cs:340-368]()

---

## Resource Data Flow

```mermaid
graph TB
    subgraph "Reading Resources"
        PEFile["PE File"]
        ManifestResourceTable["ManifestResource Table<br/>(Metadata)"]
        ResourcesHeap[".mresources<br/>(Resource Data Heap)"]
        
        PEFile --> ManifestResourceTable
        PEFile --> ResourcesHeap
        
        ManifestResourceTable -->|"offset,length"| EmbeddedResourceMD["EmbeddedResourceMD"]
        ResourcesHeap -->|"DataReaderFactory"| EmbeddedResourceMD
        
        EmbeddedResourceMD -->|"CreateReader()"| ClientRead["Client: Read Data"]
    end
    
    subgraph "Writing Resources"
        ClientWrite["Client: Create Resources"]
        ResourceList["module.Resources"]
        ModuleWriter["ModuleWriter"]
        DataReaderChunk["DataReaderChunk"]
        OutputPE["Output PE File"]
        
        ClientWrite --> ResourceList
        ResourceList --> ModuleWriter
        ModuleWriter -->|"creates chunks"| DataReaderChunk
        DataReaderChunk -->|"WriteTo()"| OutputPE
    end
```

Sources: [src/DotNet/Resource.cs:154-200](), [src/DotNet/Writer/DataReaderChunk.cs:1-98]()

---

## Working with Resources

### Accessing Module Resources

```csharp
ModuleDef module = ModuleDefMD.Load("MyAssembly.dll");

// Iterate through all resources
foreach (Resource resource in module.Resources) {
    Console.WriteLine($"{resource.Name} ({resource.ResourceType})");
    
    if (resource is EmbeddedResource embedded) {
        Console.WriteLine($"  Size: {embedded.Length} bytes");
        // Read data
        DataReader reader = embedded.CreateReader();
        byte[] data = reader.ReadBytes((int)embedded.Length);
    }
    else if (resource is AssemblyLinkedResource linked) {
        Console.WriteLine($"  Assembly: {linked.Assembly.FullName}");
    }
    else if (resource is LinkedResource file) {
        Console.WriteLine($"  File: {file.FileName}");
    }
}
```

### Adding Resources to a Module

```csharp
ModuleDef module = ...;

// Add embedded resource
byte[] imageData = File.ReadAllBytes("logo.png");
var embeddedRes = new EmbeddedResource(
    "MyApp.Logo",
    imageData,
    ManifestResourceAttributes.Public
);
module.Resources.Add(embeddedRes);

// Add assembly-linked resource
AssemblyRef mscorlibRef = module.CorLibTypes.AssemblyRef;
var linkedRes = new AssemblyLinkedResource(
    "System.Resource",
    mscorlibRef,
    ManifestResourceAttributes.Public
);
module.Resources.Add(linkedRes);
```

### Modifying Resource Visibility

```csharp
Resource resource = module.Resources[0];

// Change to public
resource.Visibility = ManifestResourceAttributes.Public;

// Or use convenience property
resource.Attributes = ManifestResourceAttributes.Private;
```

Sources: [src/DotNet/Resource.cs:34-149]()

---

## DataReaderChunk for Resource Writing

When writing resources to a PE file, `DataReaderChunk` is used to wrap resource data as a chunk that can be written to the output stream.

### Key Features

| Feature | Description |
|---------|-------------|
| **Data Storage** | Wraps a `DataReader` containing resource bytes |
| **Virtual Size** | Supports separate virtual and physical sizes |
| **Dynamic Updates** | Data can be replaced before `SetOffset()` is called |
| **Size Locking** | After `SetOffset()`, new data must match old data size |

### Lifecycle

```mermaid
graph LR
    Create["Create<br/>DataReaderChunk"]
    BeforeSetOffset["Before SetOffset:<br/>Can change data<br/>with SetData()"]
    SetOffset["SetOffset()<br/>called by writer"]
    AfterSetOffset["After SetOffset:<br/>Data size locked"]
    Write["WriteTo()<br/>writes data"]
    
    Create --> BeforeSetOffset
    BeforeSetOffset --> SetOffset
    SetOffset --> AfterSetOffset
    AfterSetOffset --> Write
```

### Usage Pattern

```csharp
// Create chunk with resource data
DataReader reader = embeddedResource.CreateReader();
var chunk = new DataReaderChunk(reader);

// Can update data before SetOffset() is called
if (needsUpdate) {
    DataReader newReader = GetUpdatedData();
    chunk.SetData(newReader);  // OK - before SetOffset()
}

// After SetOffset(), size is locked
chunk.SetOffset(fileOffset, rva);

// This would throw if new data has different size:
// chunk.SetData(differentSizedReader);  // InvalidOperationException

// Write to output
chunk.WriteTo(writer);
```

The size locking occurs because once `SetOffset()` is called, the module writer has already calculated RVAs and file offsets based on the chunk's size. Changing the size after this point would invalidate all subsequent calculations.

Sources: [src/DotNet/Writer/DataReaderChunk.cs:1-98]()

---

## ManifestResourceAttributes

Resources have attributes that control visibility and other characteristics:

```csharp
[Flags]
enum ManifestResourceAttributes {
    // Visibility
    VisibilityMask = 0x0007,
    Public         = 0x0001,  // Exported from assembly
    Private        = 0x0002,  // Private to assembly
}
```

### Visibility Semantics

| Attribute | Meaning | Usage |
|-----------|---------|-------|
| `Public` | Resource is exported and accessible to other assemblies | Public APIs, shared resources |
| `Private` | Resource is internal to the assembly | Implementation details, internal data |

The `Visibility` property on `Resource` uses `VisibilityMask` to extract only the visibility bits from `Attributes`, allowing other attribute bits to be used in the future.

Sources: [src/DotNet/Resource.cs:68-84]()

---

## Resource Implementation Column

The `ManifestResource` table has an `Implementation` column that determines the resource type:

| Implementation Value | Resource Type | Class |
|----------------------|---------------|-------|
| Null or points to File with null data | Embedded | `EmbeddedResource` |
| AssemblyRef | Assembly-Linked | `AssemblyLinkedResource` |
| File with data | Linked | `LinkedResource` |

When reading resources, dnlib checks the `Implementation` column to determine which concrete resource class to instantiate. When writing, the module writer serializes the appropriate implementation reference based on the resource type.

Sources: [src/DotNet/Resource.cs:154-368]()

---

## Summary

The dnlib resource system provides comprehensive support for .NET manifest resources:

- **Three resource types**: Embedded (most common), assembly-linked, and file-linked
- **Unified API**: Abstract `Resource` base class with type-specific implementations
- **Lazy loading**: Resources are read from metadata on-demand
- **Custom attributes**: Full support for resource attributes and debug information
- **Efficient writing**: `DataReaderChunk` enables streaming large resources without loading all into memory

Resources are accessed through `module.Resources` collection and can be created, modified, and persisted when writing assemblies.

Sources: [src/DotNet/Resource.cs:1-369](), [src/DotNet/Writer/DataReaderChunk.cs:1-98]()

---

# Page: PDB Debugging Information

# PDB Debugging Information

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
- [src/DotNet/Pdb/Dss/ReaderMetaDataImport.cs](src/DotNet/Pdb/Dss/ReaderMetaDataImport.cs)
- [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs](src/DotNet/Pdb/Dss/SymbolScopeImpl.cs)
- [src/DotNet/Pdb/Symbols/SymbolVariable.cs](src/DotNet/Pdb/Symbols/SymbolVariable.cs)
- [src/DotNet/Resource.cs](src/DotNet/Resource.cs)
- [src/DotNet/Writer/DataReaderChunk.cs](src/DotNet/Writer/DataReaderChunk.cs)

</details>



This document explains how dnlib loads and accesses Program Database (PDB) debugging information from .NET assemblies. PDB files contain source-level debugging information including local variable names, sequence points (source code mappings), and scopes. For information about writing PDB files, see [PDB File Writing](#7.4). For method body manipulation, see [MethodDef: Method Definitions](#4.2).

## Overview

dnlib supports reading three types of PDB files:
- **Windows PDB** (native format, `.pdb` file)
- **Portable PDB** (managed format, `.pdb` file)
- **Embedded Portable PDB** (stored inside the assembly)

PDB information is loaded into a `PdbState` object which provides access to debug symbols including local variable names, sequence points, scopes, and custom debug information. The system uses a `SymbolReader` abstraction to unify access across different PDB formats.

Sources: [src/DotNet/ModuleDefMD.cs:1-50](), [src/DotNet/ModuleDef.cs:509-512]()

## Loading PDB Files

### LoadPdb Methods

The `ModuleDefMD` class provides multiple overloads for loading PDB files:

```mermaid
graph TB
    subgraph "LoadPdb Entry Points"
        LoadPdb1["LoadPdb()<br/>Auto-discover PDB"]
        LoadPdb2["LoadPdb(string pdbFileName)<br/>From file path"]
        LoadPdb3["LoadPdb(byte[] pdbData)<br/>From byte array"]
        LoadPdb4["LoadPdb(DataReaderFactory)<br/>From stream"]
        LoadPdb5["LoadPdb(SymbolReader)<br/>Pre-created reader"]
    end
    
    subgraph "Factory Layer"
        Factory["SymbolReaderFactory"]
    end
    
    subgraph "Reader Implementations"
        WindowsReader["Windows PDB Reader"]
        PortableReader["Portable PDB Reader"]
        EmbeddedReader["Embedded PDB Reader"]
    end
    
    subgraph "Storage"
        PdbState["PdbState<br/>(pdbState field)"]
    end
    
    LoadPdb1 --> Factory
    LoadPdb2 --> Factory
    LoadPdb3 --> Factory
    LoadPdb4 --> Factory
    Factory --> WindowsReader
    Factory --> PortableReader
    Factory --> EmbeddedReader
    LoadPdb5 --> PdbState
    WindowsReader --> PdbState
    PortableReader --> PdbState
    EmbeddedReader --> PdbState
    
    PdbState --> Methods["Access via<br/>method.Body.PdbMethod"]
```

Sources: [src/DotNet/ModuleDefMD.cs:412-483]()

### Loading During Module Creation

PDB files can be automatically loaded during module creation using `ModuleCreationOptions`:

| Property | Type | Description |
|----------|------|-------------|
| `PdbFileOrData` | `object` | Path to PDB file, byte array, or `DataReaderFactory` |
| `TryToLoadPdbFromDisk` | `bool` | If `true`, auto-discover PDB file next to assembly |
| `PdbOptions` | `PdbReaderOptions` | Reader-specific options |

The initialization sequence is:

```mermaid
sequenceDiagram
    participant Client
    participant ModuleDefMD
    participant Options as ModuleCreationOptions
    participant Factory as SymbolReaderFactory
    participant PdbState
    
    Client->>ModuleDefMD: Load(fileName, options)
    ModuleDefMD->>ModuleDefMD: constructor
    ModuleDefMD->>ModuleDefMD: InitializePdb(options)
    ModuleDefMD->>ModuleDefMD: CreateSymbolReader(options)
    
    alt PdbFileOrData is string
        ModuleDefMD->>Factory: Create(options, metadata, fileName)
    else PdbFileOrData is byte[]
        ModuleDefMD->>Factory: Create(options, metadata, pdbData)
    else TryToLoadPdbFromDisk
        ModuleDefMD->>Factory: CreateFromAssemblyFile(options, metadata, location)
    end
    
    Factory-->>ModuleDefMD: SymbolReader
    ModuleDefMD->>ModuleDefMD: LoadPdb(symbolReader)
    ModuleDefMD->>PdbState: new PdbState(symbolReader, this)
    PdbState-->>ModuleDefMD: stored in pdbState field
```

Sources: [src/DotNet/ModuleDefMD.cs:384-410](), [src/DotNet/ModuleDef.cs:509-512]()

### Manual PDB Loading

PDB files can be loaded after module creation:

```csharp
// Auto-discover PDB file
module.LoadPdb();

// From specific file
module.LoadPdb("MyAssembly.pdb");

// From byte array
byte[] pdbBytes = File.ReadAllBytes("MyAssembly.pdb");
module.LoadPdb(pdbBytes);

// From stream
using (var stream = File.OpenRead("MyAssembly.pdb"))
{
    var factory = DataReaderFactoryFactory.Create(stream, isFileLayout: true);
    module.LoadPdb(factory);
}
```

All methods accept an optional `PdbReaderOptions` parameter to control reader behavior. Once a PDB is loaded, the `LoadPdb` method will throw `InvalidOperationException` if called again.

Sources: [src/DotNet/ModuleDefMD.cs:428-483]()

## PdbState Class

The `PdbState` class encapsulates the loaded PDB debugging information and provides the bridge between the module and the symbol reader:

```mermaid
graph LR
    subgraph "ModuleDef"
        PdbStateProp["PdbState property"]
        pdbStateField["pdbState field"]
    end
    
    subgraph "PdbState Instance"
        SymReader["SymbolReader<br/>(reader field)"]
        Module["ModuleDefMD<br/>(reference)"]
    end
    
    subgraph "Symbol Access"
        Method["MethodDef"]
        Body["CilBody"]
        PdbMethod["PdbMethod property"]
    end
    
    subgraph "Custom Debug Info"
        InitCDI["InitializeCustomDebugInfos()"]
        CDICollection["CustomDebugInfos"]
    end
    
    PdbStateProp --> pdbStateField
    pdbStateField --> SymReader
    pdbStateField --> Module
    
    Method --> Body
    Body --> PdbMethod
    PdbMethod -.accesses.-> SymReader
    
    Module --> InitCDI
    InitCDI --> SymReader
    InitCDI --> CDICollection
```

The `PdbState` is accessed via the `ModuleDef.PdbState` property. It is created during PDB loading and remains associated with the module until disposal. The `PdbState` acts as the coordinator for retrieving debug information for methods and other metadata entities.

Sources: [src/DotNet/ModuleDef.cs:509-512](), [src/DotNet/ModuleDefMD.cs:416-425]()

## SymbolReader Integration

### Reader Abstraction

The `SymbolReader` class provides a format-agnostic interface to PDB data:

```mermaid
classDiagram
    class SymbolReader {
        <<abstract>>
    }
    
    class WindowsPdbReader {
        +ISymUnmanagedReader
    }
    
    class PortablePdbReader {
        +MetadataReader
    }
    
    class EmbeddedPortablePdbReader {
        +MetadataReader
    }
    
    class SymbolReaderFactory {
        +Create() SymbolReader
        +CreateFromAssemblyFile() SymbolReader
    }
    
    SymbolReader <|-- WindowsPdbReader
    SymbolReader <|-- PortablePdbReader
    SymbolReader <|-- EmbeddedPortablePdbReader
    SymbolReaderFactory ..> SymbolReader : creates
```

The `SymbolReaderFactory` automatically detects the PDB format and creates the appropriate reader implementation. Each reader translates its native format into dnlib's common symbol model.

Sources: [src/DotNet/ModuleDefMD.cs:390-410]()

### Custom Debug Information Retrieval

Custom debug information is retrieved through the `InitializeCustomDebugInfos` method:

```mermaid
sequenceDiagram
    participant Entity as Metadata Entity<br/>(Method, Param, etc.)
    participant Module as ModuleDefMD
    participant PdbState
    participant SymReader as SymbolReader
    
    Entity->>Entity: get CustomDebugInfos
    Entity->>Module: InitializeCustomDebugInfos(token, gpContext, result)
    Module->>PdbState: InitializeCustomDebugInfos(token, gpContext, result)
    PdbState->>SymReader: Read custom debug info
    SymReader-->>PdbState: PdbCustomDebugInfo[]
    PdbState-->>Module: Add to result list
    Module-->>Entity: Result list populated
```

This method is called lazily when accessing the `CustomDebugInfos` property on various metadata entities including `ModuleDef`, `TypeDef`, `MethodDef`, `FieldDef`, `PropertyDef`, `EventDef`, `ParamDef`, `AssemblyDef`, `AssemblyRef`, `ModuleRef`, `FileDef`, and `Resource`.

Sources: [src/DotNet/ModuleDefMD.cs:485-490](), [src/DotNet/AssemblyDef.cs:176-187](), [src/DotNet/AssemblyRef.cs:143-154](), [src/DotNet/Resource.cs:124-138](), [src/DotNet/ModuleRef.cs:87-98](), [src/DotNet/ParamDef.cs:196-207](), [src/DotNet/FileDef.cs:94-104]()

## Symbol Scopes and Variables

### Scope Hierarchy

Debug information is organized hierarchically into scopes, which represent lexical blocks in source code:

```mermaid
graph TB
    Method["SymbolMethod<br/>(method-level scope)"]
    
    Method --> Scope1["SymbolScope<br/>StartOffset: 0<br/>EndOffset: 50"]
    Method --> Scope2["SymbolScope<br/>StartOffset: 51<br/>EndOffset: 100"]
    
    Scope1 --> Scope1_1["SymbolScope<br/>(nested block)"]
    Scope1 --> Scope1_2["SymbolScope<br/>(nested block)"]
    
    Scope1 -.contains.-> Var1["SymbolVariable<br/>Name: 'x'<br/>Index: 0"]
    Scope1 -.contains.-> Var2["SymbolVariable<br/>Name: 'y'<br/>Index: 1"]
    
    Scope1_1 -.contains.-> Var3["SymbolVariable<br/>Name: 'temp'<br/>Index: 2"]
    
    Scope1 -.contains.-> NS1["SymbolNamespace<br/>'System.Collections'"]
    Scope2 -.contains.-> NS2["SymbolNamespace<br/>'System.Linq'"]
    
    Scope1 -.contains.-> CDI1["PdbCustomDebugInfo[]"]
    Scope1 -.contains.-> ImportScope["PdbImportScope"]
```

Each `SymbolScope` contains:
- **Children**: Nested scopes (`IList<SymbolScope>`)
- **Locals**: Local variables (`IList<SymbolVariable>`)
- **Namespaces**: Imported namespaces (`IList<SymbolNamespace>`)
- **CustomDebugInfos**: Custom debug information (`IList<PdbCustomDebugInfo>`)
- **ImportScope**: Import scope for C# using directives (`PdbImportScope`)
- **StartOffset/EndOffset**: IL offset range

Sources: [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs:1-136]()

### SymbolVariable Properties

The `SymbolVariable` class represents a local variable:

| Property | Type | Description |
|----------|------|-------------|
| `Name` | `string` | Variable name from source code |
| `Index` | `int` | Local variable index in IL |
| `Attributes` | `PdbLocalAttributes` | Attributes (DebuggerHidden, etc.) |
| `CustomDebugInfos` | `PdbCustomDebugInfo[]` | Variable-specific debug info |

The `Index` corresponds to the local variable slot in the method's `CilBody.Variables` collection.

Sources: [src/DotNet/Pdb/Symbols/SymbolVariable.cs:1-28](), [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs:53-67]()

### Accessing Debug Information

Debug information for a method is accessed through the `MethodDef`:

```csharp
MethodDef method = /* ... */;
if (method.HasBody && method.Body.HasPdbMethod)
{
    var pdbMethod = method.Body.PdbMethod;
    
    // Access root scope
    var scope = pdbMethod.Scope;
    
    // Iterate local variables
    foreach (var local in scope.Locals)
    {
        Console.WriteLine($"Variable: {local.Name}, Index: {local.Index}");
    }
    
    // Access sequence points (line number mappings)
    foreach (var sp in pdbMethod.SequencePoints)
    {
        Console.WriteLine($"IL_{sp.Offset:X4}: Line {sp.StartLine} in {sp.Document.Url}");
    }
    
    // Iterate nested scopes
    foreach (var childScope in scope.Children)
    {
        // Process nested block...
    }
}
```

Sources: [src/DotNet/Pdb/Dss/SymbolScopeImpl.cs:53-67]()

## Custom Debug Information

Custom debug information extends PDB files with additional metadata. The `PdbCustomDebugInfo` base class has various derived types for different information kinds:

```mermaid
graph TB
    Base["PdbCustomDebugInfo<br/>(abstract base)"]
    
    Base --> AsyncMethod["PdbAsyncMethodCustomDebugInfo<br/>(async state machine mapping)"]
    Base --> DynamicLocals["PdbDynamicLocalsCustomDebugInfo<br/>(dynamic type info)"]
    Base --> TupleElementNames["PdbTupleElementNamesCustomDebugInfo<br/>(tuple member names)"]
    Base --> StateMachine["PdbStateMachineMethodCustomDebugInfo<br/>(iterator/async kickoff method)"]
    Base --> EditContinue["PdbEditAndContinueCustomDebugInfo<br/>(EnC metadata)"]
    Base --> Unknown["PdbUnknownCustomDebugInfo<br/>(unrecognized info)"]
    Base --> Embedded["PdbEmbeddedSourceCustomDebugInfo<br/>(embedded source text)"]
    Base --> SourceLink["PdbSourceLinkCustomDebugInfo<br/>(source server mapping)"]
    
    style Base fill:#f9f9f9
```

Custom debug information is attached to various entities:

| Entity | Access Path | MDToken Tag |
|--------|-------------|-------------|
| Module | `module.CustomDebugInfos` | Tag: 7 |
| Assembly | `assembly.CustomDebugInfos` | Tag: 14 |
| Type | `typeDef.CustomDebugInfos` | Tag: 0 |
| Method | `methodDef.CustomDebugInfos` | Tag: 0 |
| Field | `fieldDef.CustomDebugInfos` | Tag: 1 |
| Parameter | `paramDef.CustomDebugInfos` | Tag: 4 |
| Property | `propertyDef.CustomDebugInfos` | Tag: 9 |
| Event | `eventDef.CustomDebugInfos` | Tag: 10 |
| AssemblyRef | `assemblyRef.CustomDebugInfos` | Tag: 15 |
| ModuleRef | `moduleRef.CustomDebugInfos` | Tag: 12 |
| File | `fileDef.CustomDebugInfos` | Tag: 16 |
| Resource | `resource.CustomDebugInfos` | Tag: 18 |

The initialization is lazy - the collection is populated when first accessed by calling `InitializeCustomDebugInfos` through the PDB state.

Sources: [src/DotNet/ModuleDef.cs:162-173](), [src/DotNet/AssemblyDef.cs:176-187](), [src/DotNet/AssemblyRef.cs:143-154](), [src/DotNet/ModuleRef.cs:87-98](), [src/DotNet/ParamDef.cs:196-207](), [src/DotNet/FileDef.cs:94-104](), [src/DotNet/Resource.cs:124-138]()

## Implementation Details

### PDB Format Detection

The `SymbolReaderFactory` detects the PDB format automatically:

```mermaid
graph TB
    Start["Create SymbolReader"]
    
    Start --> CheckEmbedded{Embedded<br/>PDB in PE?}
    CheckEmbedded -->|Yes| Embedded["EmbeddedPortablePdbReader"]
    CheckEmbedded -->|No| CheckFile{PDB file<br/>provided?}
    
    CheckFile -->|No| NoPdb["Return null"]
    CheckFile -->|Yes| ReadHeader["Read PDB header"]
    
    ReadHeader --> CheckSig{Signature?}
    CheckSig -->|"BSJB"| Portable["PortablePdbReader"]
    CheckSig -->|Windows| Windows["WindowsPdbReader<br/>(COM interop)"]
    CheckSig -->|Unknown| Error["Throw exception"]
```

The embedded PDB is stored in the PE file's debug directory. Portable PDB files begin with the "BSJB" signature (Microsoft's metadata format). Windows PDB files use a different format and require COM interop through the DIA SDK.

Sources: [src/DotNet/ModuleDefMD.cs:390-410]()

### Thread Safety

The `PdbState` initialization is thread-safe using `Interlocked.CompareExchange`:

```csharp
// From ModuleDefMD.LoadPdb
if (pdbState is not null)
    throw new InvalidOperationException("PDB file has already been initialized");

var orig = Interlocked.CompareExchange(ref pdbState, new PdbState(symbolReader, this), null);
if (orig is not null)
    throw new InvalidOperationException("PDB file has already been initialized");
```

This ensures only one thread can successfully initialize the PDB state, even if multiple threads attempt to load it simultaneously. Custom debug information collections are also lazily initialized with thread-safe patterns.

Sources: [src/DotNet/ModuleDefMD.cs:416-425](), [src/DotNet/ModuleDef.cs:172-173]()

### Disposal

The `PdbState` should be disposed to release resources:

```csharp
// ModuleDef.Dispose calls pdbState?.Dispose()
public override void Dispose(bool disposing)
{
    base.Dispose(disposing);
    if (disposing)
    {
        var md = metadata;
        if (md is not null)
            md.Dispose();
        metadata = null;
    }
}
```

The disposal chain releases the symbol reader and any associated COM objects (for Windows PDB) or managed resources (for Portable PDB).

Sources: [src/DotNet/ModuleDefMD.cs:654-664](), [src/DotNet/ModuleDef.cs:863-873]()

---

# Page: CIL Instructions

# CIL Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/DotNet/CallingConventionSig.cs](src/DotNet/CallingConventionSig.cs)
- [src/DotNet/Emit/Instruction.cs](src/DotNet/Emit/Instruction.cs)
- [src/DotNet/EventDef.cs](src/DotNet/EventDef.cs)
- [src/DotNet/FieldDef.cs](src/DotNet/FieldDef.cs)
- [src/DotNet/GenericParam.cs](src/DotNet/GenericParam.cs)
- [src/DotNet/ICodedToken.cs](src/DotNet/ICodedToken.cs)
- [src/DotNet/MethodDef.cs](src/DotNet/MethodDef.cs)
- [src/DotNet/ModuleCreationOptions.cs](src/DotNet/ModuleCreationOptions.cs)
- [src/DotNet/PropertyDef.cs](src/DotNet/PropertyDef.cs)
- [src/DotNet/TypeDef.cs](src/DotNet/TypeDef.cs)

</details>



## Purpose and Scope

This page documents the `Instruction` class and related functionality for working with Common Intermediate Language (CIL) instructions in dnlib. CIL instructions are the fundamental building blocks of .NET method bodies, representing individual opcodes and their operands.

For information about method bodies that contain instructions, see [MethodDef: Method Definitions](#4.2). For details on reading and parsing method bodies from metadata, see [Metadata Tables and Streams](#3.3).

---

## Instruction Class Structure

The `Instruction` class in [src/DotNet/Emit/Instruction.cs:8-11]() represents a single CIL instruction consisting of an opcode and an optional operand. Each instruction maintains its offset within the method body and can optionally reference a PDB sequence point for debugging information.

```mermaid
graph TB
    subgraph "Instruction Components"
        Instr["Instruction"]
        Instr --> OpCode["OpCode<br/>The operation to perform"]
        Instr --> Operand["Operand (object)<br/>The instruction argument"]
        Instr --> Offset["Offset (uint)<br/>Position in method body"]
        Instr --> SeqPoint["SequencePoint<br/>PDB debug info"]
    end
    
    subgraph "Operand Types"
        Operand -.can be.-> NoOperand["null<br/>No operand"]
        Operand -.can be.-> Primitive["Primitive Types<br/>int, long, float, double<br/>string, byte, sbyte"]
        Operand -.can be.-> Branch["Branch Targets<br/>Instruction<br/>IList&lt;Instruction&gt;"]
        Operand -.can be.-> Metadata["Metadata Tokens<br/>ITypeDefOrRef<br/>IMethod, IField<br/>MethodSig, Parameter, Local"]
    end
    
    subgraph "Usage Context"
        CilBody["CilBody.Instructions"]
        MethodDef["MethodDef.Body"]
        
        MethodDef --> CilBody
        CilBody --> Instr
    end
```

**Sources:** [src/DotNet/Emit/Instruction.cs:8-52]()

---

## Creating Instructions

Instructions are created using static factory methods on the `Instruction` class. Each factory method corresponds to a specific operand type and validates that the opcode accepts that operand type.

### Factory Method Overview

| Method Signature | Operand Type | Example Opcodes |
|-----------------|--------------|-----------------|
| `Create(OpCode)` | None | `nop`, `ret`, `ldarg.0` |
| `Create(OpCode, byte)` | Byte | `unaligned` |
| `Create(OpCode, sbyte)` | SByte | `ldc.i4.s` |
| `Create(OpCode, int)` | Int32 | `ldc.i4` |
| `Create(OpCode, long)` | Int64 | `ldc.i8` |
| `Create(OpCode, float)` | Single | `ldc.r4` |
| `Create(OpCode, double)` | Double | `ldc.r8` |
| `Create(OpCode, string)` | String | `ldstr` |
| `Create(OpCode, Instruction)` | Branch target | `br`, `beq`, `blt` |
| `Create(OpCode, IList<Instruction>)` | Switch targets | `switch` |
| `Create(OpCode, ITypeDefOrRef)` | Type reference | `newobj`, `castclass`, `isinst` |
| `Create(OpCode, IField)` | Field reference | `ldfld`, `stfld` |
| `Create(OpCode, IMethod)` | Method reference | `call`, `callvirt` |
| `Create(OpCode, MethodSig)` | Method signature | `calli` |
| `Create(OpCode, Parameter)` | Parameter | `ldarg`, `starg` |
| `Create(OpCode, Local)` | Local variable | `ldloc`, `stloc` |
| `Create(OpCode, ITokenOperand)` | Generic token | `ldtoken` |

**Sources:** [src/DotNet/Emit/Instruction.cs:54-275]()

### Ldc.I4 Optimization

The `CreateLdcI4()` method [src/DotNet/Emit/Instruction.cs:278-298]() automatically selects the most compact instruction form for loading a 32-bit integer constant:

```mermaid
graph LR
    Input["CreateLdcI4(int value)"]
    
    Input --> CheckSpecial{"-1 to 8?"}
    CheckSpecial -->|Yes| Macro["ldc.i4.m1 to ldc.i4.8<br/>0 bytes operand"]
    CheckSpecial -->|No| CheckSByte{"-128 to 127?"}
    
    CheckSByte -->|Yes| Short["ldc.i4.s<br/>1 byte operand"]
    CheckSByte -->|No| Full["ldc.i4<br/>4 byte operand"]
```

This optimization reduces code size by using macro instructions (e.g., `ldc.i4.0` through `ldc.i4.8`) or the short form (`ldc.i4.s`) when possible.

**Sources:** [src/DotNet/Emit/Instruction.cs:278-298]()

---

## Instruction Properties

### Core Properties

The `Instruction` class exposes the following properties:

- **`OpCode`** [src/DotNet/Emit/Instruction.cs:15]() - The opcode defining the operation to perform
- **`Operand`** [src/DotNet/Emit/Instruction.cs:20]() - The operand value (may be null for no-operand instructions)
- **`Offset`** [src/DotNet/Emit/Instruction.cs:25]() - The byte offset of this instruction within the method body
- **`SequencePoint`** [src/DotNet/Emit/Instruction.cs:30]() - Optional PDB debug information linking the instruction to source code

### Size Calculation

The `GetSize()` method [src/DotNet/Emit/Instruction.cs:304-339]() calculates the total byte size of an instruction including its opcode and operand:

```mermaid
graph TD
    Start["GetSize()"]
    Start --> OpSize["Base: opCode.Size<br/>1 or 2 bytes"]
    
    OpSize --> CheckOperand{"Operand Type?"}
    
    CheckOperand -->|"InlineNone"| Size0["+0 bytes"]
    CheckOperand -->|"InlineBrTarget<br/>InlineField<br/>InlineI<br/>InlineMethod<br/>etc."| Size4["+4 bytes"]
    CheckOperand -->|"InlineI8<br/>InlineR"| Size8["+8 bytes"]
    CheckOperand -->|"InlineSwitch"| SizeSwitch["+4 + (count * 4) bytes"]
    CheckOperand -->|"InlineVar"| Size2["+2 bytes"]
    CheckOperand -->|"ShortInlineBrTarget<br/>ShortInlineI<br/>ShortInlineVar<br/>ShortInlineR"| Size1["+1 byte"]
    
    Size0 --> Return["Return total size"]
    Size4 --> Return
    Size8 --> Return
    SizeSwitch --> Return
    Size2 --> Return
    Size1 --> Return
```

**Sources:** [src/DotNet/Emit/Instruction.cs:304-339]()

---

## Stack Manipulation Analysis

CIL instructions manipulate the evaluation stack, and dnlib provides methods to track stack depth changes.

### UpdateStack Method

The `UpdateStack()` method [src/DotNet/Emit/Instruction.cs:343-361]() updates the current stack depth based on the instruction's push/pop behavior:

```csharp
// Example usage tracking stack depth
int stack = 0;
foreach (var instr in body.Instructions) {
    instr.UpdateStack(ref stack, methodHasReturnValue);
    // stack now contains the depth after this instruction
}
```

### CalculateStackUsage Method

The `CalculateStackUsage()` method [src/DotNet/Emit/Instruction.cs:364-451]() determines how many values an instruction pushes and pops:

```mermaid
graph TB
    Start["CalculateStackUsage()"]
    
    Start --> CheckFlow{"FlowControl Type?"}
    
    CheckFlow -->|"Call"| CallPath["Call Path"]
    CheckFlow -->|"Other"| NonCallPath["Non-Call Path"]
    
    CallPath --> CheckCallType{"Call Type?"}
    CheckCallType -->|"jmp"| JmpResult["pushes = 0<br/>pops = 0"]
    CheckCallType -->|"newobj"| NewObjCalc["pushes = 1<br/>pops = params.Count + sentinel"]
    CheckCallType -->|"call/callvirt"| CallCalc["pushes = 0 or 1<br/>pops = params + this"]
    CheckCallType -->|"calli"| CalliCalc["pushes = 0 or 1<br/>pops = params + this + 1"]
    
    NonCallPath --> CheckPush{"StackBehaviourPush?"}
    CheckPush -->|"Push0"| Push0["pushes = 0"]
    CheckPush -->|"Push1/Pushi/etc."| Push1["pushes = 1"]
    CheckPush -->|"Push1_push1"| Push2["pushes = 2"]
    
    NonCallPath --> CheckPop{"StackBehaviourPop?"}
    CheckPop -->|"Pop0"| Pop0["pops = 0"]
    CheckPop -->|"Pop1"| Pop1["pops = 1"]
    CheckPop -->|"Pop1_pop1"| Pop2["pops = 2"]
    CheckPop -->|"PopAll"| PopAll["pops = -1<br/>clears stack"]
    CheckPop -->|"Varpop"| PopVar["pops = variable"]
```

**Key behaviors:**
- **Call instructions** require special handling to account for parameters, return values, and the implicit `this` parameter
- **PopAll** (e.g., `ret` instruction) returns `pops = -1` to indicate the stack should be cleared
- **Variable pop** instructions (like `call`) calculate pops based on the method signature

**Sources:** [src/DotNet/Emit/Instruction.cs:364-451]()

---

## Integration with Method Bodies

Instructions exist within a `CilBody`, which is attached to a `MethodDef`. The relationship between these components is:

```mermaid
graph TB
    MethodDef["MethodDef"]
    MethodDef --> Body["Body (CilBody)"]
    
    Body --> Instructions["Instructions (IList&lt;Instruction&gt;)"]
    Body --> ExceptionHandlers["ExceptionHandlers"]
    Body --> Variables["Variables (Locals)"]
    Body --> MaxStack["MaxStack"]
    Body --> InitLocals["InitLocals"]
    
    Instructions --> Instr1["Instruction[0]"]
    Instructions --> Instr2["Instruction[1]"]
    Instructions --> InstrN["Instruction[n]"]
    
    Instr1 --> Branch{{"Branch Target?"}}
    Branch -->|Yes| Instr2
    
    ExceptionHandlers --> HandlerFilter["FilterStart"]
    ExceptionHandlers --> HandlerTry["TryStart/TryEnd"]
    ExceptionHandlers --> HandlerHandler["HandlerStart/HandlerEnd"]
    
    HandlerFilter -.references.-> Instr1
    HandlerTry -.references.-> Instr1
    HandlerHandler -.references.-> Instr2
```

**Sources:** [src/DotNet/MethodDef.cs:390-412](), [src/DotNet/TypeDef.cs:1056-1077]()

### Example: Creating a Simple Method Body

The following example from [src/DotNet/TypeDef.cs:1063-1077]() shows how instructions are used to create a static constructor:

```csharp
// Creating a .cctor with just a ret instruction
var cctor = new MethodDefUser(
    ".cctor",
    MethodSig.CreateStatic(module.CorLibTypes.Void),
    MethodImplAttributes.IL | MethodImplAttributes.Managed,
    MethodAttributes.Private | MethodAttributes.Static | 
    MethodAttributes.HideBySig | MethodAttributes.SpecialName | 
    MethodAttributes.RTSpecialName
);

var body = new CilBody();
body.InitLocals = true;
body.MaxStack = 8;
body.Instructions.Add(OpCodes.Ret.ToInstruction());
cctor.Body = body;
```

**Sources:** [src/DotNet/TypeDef.cs:1056-1077]()

---

## Operand Type Reference

The following table maps instruction operand types to their corresponding .NET types and example use cases:

| OperandType | .NET Type | Factory Method | Example Instructions |
|-------------|-----------|----------------|---------------------|
| `InlineNone` | - | `Create(OpCode)` | `nop`, `ret`, `dup`, `pop` |
| `ShortInlineI` | `sbyte` | `Create(OpCode, sbyte)` | `ldc.i4.s` |
| `InlineI` | `int` | `Create(OpCode, int)` | `ldc.i4` |
| `InlineI8` | `long` | `Create(OpCode, long)` | `ldc.i8` |
| `ShortInlineR` | `float` | `Create(OpCode, float)` | `ldc.r4` |
| `InlineR` | `double` | `Create(OpCode, double)` | `ldc.r8` |
| `InlineString` | `string` | `Create(OpCode, string)` | `ldstr` |
| `ShortInlineBrTarget` | `Instruction` | `Create(OpCode, Instruction)` | `br.s`, `beq.s` |
| `InlineBrTarget` | `Instruction` | `Create(OpCode, Instruction)` | `br`, `beq` |
| `InlineSwitch` | `IList<Instruction>` | `Create(OpCode, IList<Instruction>)` | `switch` |
| `InlineType` | `ITypeDefOrRef` | `Create(OpCode, ITypeDefOrRef)` | `newobj`, `castclass`, `box` |
| `InlineField` | `IField` | `Create(OpCode, IField)` | `ldfld`, `stfld`, `ldsfld` |
| `InlineMethod` | `IMethod` | `Create(OpCode, IMethod)` | `call`, `callvirt`, `newobj` |
| `InlineSig` | `MethodSig` | `Create(OpCode, MethodSig)` | `calli` |
| `ShortInlineVar` | `Parameter` / `Local` | `Create(OpCode, Parameter/Local)` | `ldloc.s`, `ldarg.s` |
| `InlineVar` | `Parameter` / `Local` | `Create(OpCode, Parameter/Local)` | `ldloc`, `ldarg` |
| `InlineTok` | `ITokenOperand` | `Create(OpCode, ITokenOperand)` | `ldtoken` |
| `Unaligned` | `byte` | `Create(OpCode, byte)` | `unaligned` |

**Sources:** [src/DotNet/Emit/Instruction.cs:59-275]()

---

## Working with Branch Instructions

Branch instructions reference other instructions as targets. dnlib handles this through direct instruction references:

```mermaid
graph LR
    subgraph "Branch Instruction Flow"
        I0["Instruction 0<br/>ldarg.0"]
        I1["Instruction 1<br/>ldc.i4.0"]
        I2["Instruction 2<br/>beq<br/>Operand = I5"]
        I3["Instruction 3<br/>ldc.i4.1"]
        I4["Instruction 4<br/>br<br/>Operand = I6"]
        I5["Instruction 5<br/>ldc.i4.0"]
        I6["Instruction 6<br/>ret"]
    end
    
    I0 --> I1
    I1 --> I2
    I2 -->|condition true| I5
    I2 -->|condition false| I3
    I3 --> I4
    I4 --> I6
    I5 --> I6
```

When creating branch instructions, set the `Operand` property to the target `Instruction` object. The module writer will automatically calculate the correct branch offset when serializing the method body.

**Sources:** [src/DotNet/Emit/Instruction.cs:150-171]()

---

## Stack Behavior Constants

Instructions define their stack behavior through the `OpCode.StackBehaviourPush` and `OpCode.StackBehaviourPop` properties:

**Push Behaviors:**
- `Push0` - Pushes nothing
- `Push1` - Pushes one value
- `Push1_push1` - Pushes two values
- `Pushi`, `Pushi8`, `Pushr4`, `Pushr8`, `Pushref` - Pushes specific type
- `Varpush` - Variable (call instructions only)

**Pop Behaviors:**
- `Pop0` - Pops nothing
- `Pop1` - Pops one value
- `Pop1_pop1` - Pops two values
- `Popi`, `Popi_pop1`, `Popi_popi`, etc. - Pop specific combinations
- `PopAll` - Clears stack (e.g., `ret`)
- `Varpop` - Variable (call instructions only)

The `CalculateStackUsage()` method [src/DotNet/Emit/Instruction.cs:416-451]() interprets these behaviors to determine exact push/pop counts.

**Sources:** [src/DotNet/Emit/Instruction.cs:416-451]()

---

# Page: Mixed-Mode and Native Modules

# Mixed-Mode and Native Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DotNet/Writer/Metadata.cs](src/DotNet/Writer/Metadata.cs)
- [src/DotNet/Writer/ModuleWriter.cs](src/DotNet/Writer/ModuleWriter.cs)
- [src/DotNet/Writer/ModuleWriterBase.cs](src/DotNet/Writer/ModuleWriterBase.cs)
- [src/DotNet/Writer/NativeModuleWriter.cs](src/DotNet/Writer/NativeModuleWriter.cs)
- [src/DotNet/Writer/PEHeaders.cs](src/DotNet/Writer/PEHeaders.cs)
- [src/PE/PEExtensions.cs](src/PE/PEExtensions.cs)

</details>



This page documents dnlib's support for **mixed-mode assemblies** (also called **native modules** or **C++/CLI assemblies**), which contain both managed .NET code and native machine code. Mixed-mode modules require special handling during writing to preserve native code sections, vtable fixups, and method token stability.

For pure managed assembly writing, see [Module Writer Architecture](#7.1). For metadata preservation strategies, see [Metadata Serialization](#7.2).

---

## Overview

**Mixed-mode assemblies** are .NET modules that contain:
- Managed IL code (.NET methods)
- Native x86/x64 machine code (C++ methods, IJW "It Just Works" compiled code)
- VTable fixups for native-to-managed transitions
- Native data sections

These assemblies are typically produced by:
- **C++/CLI** compilers (`/clr` flag in Visual C++)
- **Managed C++** projects
- Assemblies with native exports or native entry points

The standard `ModuleWriter` cannot handle mixed-mode assemblies because it creates an entirely new PE file, which would lose all native code. The `NativeModuleWriter` class solves this by **reusing the original PE image** and only updating the managed metadata portions.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:1-60](), [src/DotNet/Writer/ModuleWriter.cs:20-24]()

---

## ModuleWriter vs NativeModuleWriter

```mermaid
graph TB
    subgraph "Input Analysis"
        Module["ModuleDef"]
        CheckNative{"Contains<br/>native code?"}
    end
    
    subgraph "Pure Managed Path"
        MW["ModuleWriter"]
        CreateNew["Create new PE<br/>from scratch"]
        NewSections["Generate all<br/>sections fresh"]
    end
    
    subgraph "Mixed-Mode Path"
        NMW["NativeModuleWriter"]
        ReuseOriginal["Reuse original<br/>PE image"]
        PreserveSections["Keep native<br/>sections intact"]
    end
    
    Module --> CheckNative
    CheckNative -->|"No native code"| MW
    CheckNative -->|"Has native code,<br/>VTable fixups,<br/>or IJW"| NMW
    
    MW --> CreateNew --> NewSections
    NMW --> ReuseOriginal --> PreserveSections
    
    NewSections --> OutputPure["Pure managed<br/>.dll/.exe"]
    PreserveSections --> OutputMixed["Mixed-mode<br/>.dll/.exe"]
```

**Diagram: Writer Selection Strategy**

| Feature | ModuleWriter | NativeModuleWriter |
|---------|--------------|-------------------|
| Input requirement | Any `ModuleDef` | `ModuleDefMD` only (requires original PE) |
| Native code support | ❌ Lost | ✅ Preserved |
| VTable fixups | ❌ Not updated | ✅ Updated with new tokens |
| PE structure | Entirely new | Reuses original sections |
| Metadata location | New location | Attempts to reuse old location |
| Method token stability | Not required | **Critical** - tokens must be preserved |
| Extra PE data | ❌ Lost | ✅ Optionally preserved |
| Performance | Faster (simpler) | Slower (more complex) |

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:55-59](), [src/DotNet/Writer/ModuleWriter.cs:20-24]()

---

## NativeModuleWriter Architecture

### Core Components

```mermaid
graph TB
    subgraph "Input"
        ModuleDefMD["ModuleDefMD<br/>(original module)"]
        PEImage["IPEImage<br/>(original PE)"]
    end
    
    subgraph "NativeModuleWriter Components"
        NMW["NativeModuleWriter"]
        Options["NativeModuleWriterOptions"]
        OrigSections["List&lt;OrigSection&gt;<br/>Original PE sections"]
        ReusedChunks["List&lt;ReusedChunkInfo&gt;<br/>Metadata to reuse"]
    end
    
    subgraph "PE Section Handling"
        OrigText[".text<br/>(original code)"]
        OrigRdata[".rdata<br/>(original data)"]
        OrigData[".data<br/>(original data)"]
        NewText[".text<br/>(new metadata)"]
        NewRsrc[".rsrc<br/>(new resources)"]
    end
    
    subgraph "Reuse Strategy"
        CheckFit{"New metadata<br/>fits in old<br/>location?"}
        ReuseMetadata["Reuse old RVA"]
        NewLocation["New location"]
    end
    
    ModuleDefMD --> NMW
    PEImage --> NMW
    Options --> NMW
    
    NMW --> OrigSections
    NMW --> ReusedChunks
    
    OrigSections --> OrigText
    OrigSections --> OrigRdata
    OrigSections --> OrigData
    
    NMW --> NewText
    NMW --> NewRsrc
    
    NewText --> CheckFit
    CheckFit -->|"Yes"| ReuseMetadata
    CheckFit -->|"No"| NewLocation
    
    ReuseMetadata --> ReusedChunks
```

**Diagram: NativeModuleWriter Component Architecture**

The `NativeModuleWriter` class maintains a dual-section system:
- **Original sections** (`OrigSection`) preserve native code and data
- **New sections** contain updated managed metadata

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:59-189]()

---

## Original Section Preservation

### OrigSection Class

The `OrigSection` class represents a preserved PE section from the original module:

```mermaid
classDiagram
    class OrigSection {
        +ImageSectionHeader PESection
        +DataReaderChunk Chunk
        +Dispose()
        +ToString() string
    }
    
    class ImageSectionHeader {
        +string DisplayName
        +RVA VirtualAddress
        +uint VirtualSize
        +uint SizeOfRawData
        +FileOffset PointerToRawData
    }
    
    class DataReaderChunk {
        +DataReader CreateReader()
        +FileOffset FileOffset
        +RVA RVA
    }
    
    OrigSection --> ImageSectionHeader
    OrigSection --> DataReaderChunk
```

**Diagram: OrigSection Structure**

The writer creates `OrigSection` instances for all sections in the original PE:

```mermaid
sequenceDiagram
    participant NMW as NativeModuleWriter
    participant PI as IPEImage
    participant OS as OrigSection
    
    NMW->>NMW: CreateRawSections()
    loop For each section
        NMW->>PI: ImageSectionHeaders[i]
        PI-->>NMW: ImageSectionHeader
        NMW->>OS: new OrigSection(header)
        NMW->>PI: CreateReader(RVA, size)
        PI-->>NMW: DataReader
        NMW->>OS: Chunk = DataReaderChunk(reader)
    end
```

**Diagram: Original Section Loading Process**

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:114-138](), [src/DotNet/Writer/NativeModuleWriter.cs:270-284]()

---

## PE Reuse Optimization

When `OptimizeImageSize` is enabled, `NativeModuleWriter` attempts to fit new metadata in the old PE locations to minimize file size growth.

### Reuse Strategy

```mermaid
flowchart TD
    Start["Initialize()"] --> CreateMeta["metadata.CreateTables()"]
    CreateMeta --> CheckOpt{"OptimizeImageSize<br/>enabled?"}
    
    CheckOpt -->|"No"| StandardWrite["Write to new locations"]
    CheckOpt -->|"Yes"| TryReuse["Attempt PE reuse"]
    
    TryReuse --> CheckMD["Check metadata<br/>RVA/Size"]
    CheckMD --> FitsMD{"New MD fits<br/>in old location?"}
    
    FitsMD -->|"Yes"| ReuseMD["ReuseIfPossible(metadata)"]
    FitsMD -->|"No"| NewMDLoc["New metadata location"]
    
    ReuseMD --> CheckRes["Check resources"]
    CheckRes --> FitsRes{"Resources fit<br/>in old location?"}
    
    FitsRes -->|"Yes"| ReuseRes["ReuseIfPossible(win32Resources)"]
    FitsRes -->|"No"| NewResLoc["New resource location"]
    
    ReuseRes --> CheckMB["Check method bodies"]
    CheckMB --> ReuseAllMB{"All method bodies<br/>reused?"}
    
    ReuseAllMB -->|"Yes"| RemoveMB["textSection.Remove(methodBodies)"]
    ReuseAllMB -->|"No"| KeepMB["Keep method bodies chunk"]
    
    RemoveMB --> WriteFile["WriteFile()"]
    KeepMB --> WriteFile
    NewMDLoc --> WriteFile
    NewResLoc --> WriteFile
    StandardWrite --> WriteFile
```

**Diagram: PE Reuse Optimization Flow**

The `ReuseIfPossible` method checks multiple conditions:

**Conditions for Reusing a Chunk:**
1. Original RVA and size are non-zero
2. Chunk exists and supports reuse (`IReuseChunk`)
3. New size fits in old size: `chunk.CanReuse(origRva, origSize)`
4. Alignment is correct: `(origRva & (alignment-1)) == 0`
5. No overlap with other reused chunks

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:387-419](), [src/DotNet/Writer/NativeModuleWriter.cs:347-366]()

---

## Token and RID Preservation

Mixed-mode assemblies often call `Module.ResolveMethod()` and similar reflection APIs at runtime, which rely on stable metadata tokens. The `NativeModuleWriterOptions` constructor automatically enables token preservation:

```mermaid
graph LR
    subgraph "Token Preservation Flags"
        PMR["PreserveAllMethodRids<br/>(Method, MemberRef, MethodSpec)"]
        PTR["PreserveTypeRefRids"]
        PTD["PreserveTypeDefRids"]
        PTS["PreserveTypeSpecRids"]
    end
    
    subgraph "Why Needed"
        Reflection["Module.ResolveMethod()<br/>at runtime"]
        VTable["VTable fixup tokens<br/>must remain valid"]
        BlobHeap["#Blob heap size<br/>must not grow"]
    end
    
    subgraph "Consequences"
        StableTokens["Stable metadata tokens"]
        SmallerBlob["Smaller #Blob heap"]
        FitsInOld["New MD fits in<br/>old location"]
    end
    
    PMR --> Reflection
    PTR --> VTable
    PTD --> VTable
    PTS --> BlobHeap
    
    Reflection --> StableTokens
    VTable --> StableTokens
    BlobHeap --> SmallerBlob
    
    StableTokens --> FitsInOld
    SmallerBlob --> FitsInOld
```

**Diagram: Token Preservation Requirements**

The constructor sets these flags automatically:

```
MetadataOptions.Flags |= MetadataFlags.PreserveAllMethodRids;

if (optimizeImageSize) {
    MetadataOptions.Flags |= MetadataFlags.PreserveTypeRefRids | 
                             MetadataFlags.PreserveTypeDefRids | 
                             MetadataFlags.PreserveTypeSpecRids;
}
```

**Why this matters:** TypeDefOrRef tokens are encoded in signatures stored in the `#Blob` heap. If these tokens change, signatures must be rewritten, growing the `#Blob` heap and potentially preventing the new metadata from fitting in the old location.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:39-52](), [src/DotNet/Writer/Metadata.cs:21-98]()

---

## VTable Fixups

**VTable fixups** are tables that map native vtable slots to managed methods. They enable native code to call managed methods through function pointers.

### VTable Structure

```mermaid
classDiagram
    class VTableFixups {
        +RVA RVA
        +IList~VTable~ VTables
    }
    
    class VTable {
        +RVA RVA
        +VTableFlags Flags
        +IList~IMethod~ Methods
        +bool Is64Bit
    }
    
    class VTableFlags {
        <<enumeration>>
        _32Bit
        _64Bit
        FromUnmanaged
        CallMostDerived
    }
    
    VTableFixups --> VTable
    VTable --> VTableFlags
    VTable --> IMethod
```

**Diagram: VTable Fixups Data Structure**

### VTable Update Process

When writing a mixed-mode assembly, `NativeModuleWriter` must update vtable entries with new method tokens:

```mermaid
sequenceDiagram
    participant NMW as NativeModuleWriter
    participant W as DataWriter
    participant VTF as VTableFixups
    participant Meta as Metadata
    
    NMW->>NMW: UpdateVTableFixups(writer)
    NMW->>VTF: Get RVA
    NMW->>NMW: ToWriterOffset(vtableRva)
    
    loop For each VTable
        NMW->>W: Write VTable header<br/>(RVA, count, flags)
        NMW->>VTF: Get VTable.RVA
        NMW->>NMW: ToWriterOffset(tableRva)
        
        loop For each Method in VTable
            NMW->>VTF: Get IMethod
            NMW->>Meta: GetRid(method)
            Meta-->>NMW: New RID
            NMW->>NMW: Create MDToken(table, rid)
            NMW->>W: Write token (32 or 64 bit)
        end
    end
```

**Diagram: VTable Update Sequence**

The `UpdateVTableFixups` method performs these steps:
1. Locate vtable fixup table in original PE using COR20 header's `VTableFixups` data directory
2. For each vtable, write header (RVA, method count, flags)
3. Seek to vtable's method array location
4. For each method slot:
   - Get new metadata token from `Metadata.GetRid()`
   - Write token (4 bytes for 32-bit, 8 bytes for 64-bit)
5. Preserve the vtable structure in the COR20 header

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:771-806]()

---

## NativeModuleWriterOptions

### Configuration Options

```mermaid
classDiagram
    class NativeModuleWriterOptions {
        +bool KeepExtraPEData
        +bool KeepWin32Resources
        -bool OptimizeImageSize
        +NativeModuleWriterOptions(module, optimizeImageSize)
    }
    
    class ModuleWriterOptionsBase {
        +PEHeadersOptions PEHeadersOptions
        +Cor20HeaderOptions Cor20HeaderOptions
        +MetadataOptions MetadataOptions
        +bool ShareMethodBodies
        +bool AddCheckSum
        +bool WritePdb
    }
    
    NativeModuleWriterOptions --|> ModuleWriterOptionsBase
```

**Diagram: NativeModuleWriterOptions Class Hierarchy**

### Key Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `KeepExtraPEData` | `bool` | `false` | Preserve extra data after PE file (used by some protectors) |
| `KeepWin32Resources` | `bool` | `false` | Keep original Win32 resources instead of updating |
| `OptimizeImageSize` | `bool` | Constructor param | Enable PE reuse optimization |

### Constructor Behavior

```csharp
public NativeModuleWriterOptions(ModuleDefMD module, bool optimizeImageSize)
```

The constructor automatically:
1. Sets `MetadataFlags.PreserveAllMethodRids` (always)
2. If `optimizeImageSize` is true:
   - Sets `MetadataFlags.PreserveTypeRefRids`
   - Sets `MetadataFlags.PreserveTypeDefRids`
   - Sets `MetadataFlags.PreserveTypeSpecRids`
3. Inherits all base options from `ModuleWriterOptionsBase`

**KeepExtraPEData Example:**
Some obfuscators or packers append encrypted data after the PE file. If the module reads this data at runtime (e.g., via file I/O), set `KeepExtraPEData = true` to preserve it.

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:15-53]()

---

## Writing Process

### Complete Write Pipeline

```mermaid
flowchart TD
    Start["NativeModuleWriter.Write()"] --> Init["Initialize()"]
    
    Init --> CreateSec["CreateSections():<br/>- CreatePESections<br/>- CreateRawSections<br/>- CreateExtraData"]
    
    CreateSec --> CreateChk["CreateChunks():<br/>- CreateMetadataChunks<br/>- CreateDebugDirectory<br/>- imageCor20Header"]
    
    CreateChk --> AddChk["AddChunksToSections():<br/>Add to textSection"]
    
    AddChk --> CreateTab["metadata.CreateTables()"]
    
    CreateTab --> WriteFile["WriteFile()"]
    
    WriteFile --> GetEP["GetEntryPoint():<br/>Managed or native?"]
    
    GetEP --> WritePDB["WritePdbFile()"]
    WritePDB --> CalcRVA["CalculateRvasAndFileOffsets()"]
    
    CalcRVA --> TryReuse{"OptimizeImageSize?"}
    TryReuse -->|"Yes"| ReuseLogic["Attempt to reuse:<br/>- Metadata<br/>- Win32Resources<br/>- COR20Header<br/>- Method bodies"]
    TryReuse -->|"No"| SkipReuse["Use new locations"]
    
    ReuseLogic --> WriteChunks["WriteChunks():<br/>Write all sections"]
    SkipReuse --> WriteChunks
    
    WriteChunks --> UpdateHeaders["UpdateHeaderFields():<br/>- PE file header<br/>- Optional header<br/>- Section headers<br/>- COR20 header"]
    
    UpdateHeaders --> UpdateVT["UpdateVTableFixups():<br/>Write new method tokens"]
    
    UpdateVT --> StrongName["StrongNameSign()"]
    StrongName --> Checksum["Write PE checksum"]
    Checksum --> End["Complete"]
```

**Diagram: NativeModuleWriter Complete Write Pipeline**

### Header Updates

The `UpdateHeaderFields` method updates PE headers while preserving native structures:

**Updated Fields:**
- `IMAGE_FILE_HEADER.NumberOfSections` (original + new sections)
- `IMAGE_OPTIONAL_HEADER.SizeOfCode`, `SizeOfInitdData`, etc.
- Data directory entry 2 (Win32 Resources) if new resources written
- Data directory entry 4 (Security/Certificate) - **cleared** (strong name invalidates certificates)
- Data directory entry 6 (Debug) - updated with new debug directory
- Data directory entry 14 (COR20 Metadata) - points to new COR20 header

**Preserved Fields from COR20 Header:**
- `CodeManagerTable`
- `VTableFixups` (structure preserved, tokens updated)
- `ExportAddressTableJumps`
- `ManagedNativeHeader`

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:204-503](), [src/DotNet/Writer/NativeModuleWriter.cs:549-678]()

---

## Example Usage

### Writing a C++/CLI Assembly

```csharp
// Load a mixed-mode module
var module = ModuleDefMD.Load(@"MixedMode.dll");

// Create writer with optimization
var options = new NativeModuleWriterOptions(module, optimizeImageSize: true) {
    KeepExtraPEData = true,  // Preserve any appended data
    KeepWin32Resources = false  // Update Win32 resources
};

// Write to new file
module.NativeWrite(@"MixedMode_Modified.dll", options);
```

### When to Use NativeModuleWriter

✅ **Use NativeModuleWriter when:**
- Assembly contains C++/CLI code
- Module has VTable fixups (`module.VTableFixups != null`)
- Module has native entry point (`module.NativeEntryPoint != 0`)
- Module calls `Module.ResolveMethod()` at runtime
- You need to preserve exact method tokens

❌ **Use ModuleWriter when:**
- Pure managed assembly (C#, VB.NET, F#)
- No native code or IJW compilation
- Creating a new assembly from scratch
- Tokens can change freely

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:180-203]()

---

## Technical Limitations

### Requirements
- **Input must be `ModuleDefMD`:** Requires access to original PE image via `IPEImage`
- **Method RVAs must be stable:** Native code may reference managed methods by RVA
- **File format preserved:** Cannot change 32-bit ↔ 64-bit architecture

### Optimization Constraints
- If new metadata is larger than old, reuse fails → file grows
- TypeDefOrRef token changes cause `#Blob` heap growth
- Strong name signing invalidates certificates (data directory 4 cleared)

### Debug Support
- PDB writing supported (both Windows and Portable PDB)
- Original PDB is not preserved or updated automatically
- Method token stability ensures PDB remains valid if recreated

**Sources:** [src/DotNet/Writer/NativeModuleWriter.cs:387-419](), [src/DotNet/Writer/ModuleWriterBase.cs:689-705]()

---

## Related Components

- **ModuleWriter** ([7.1](#7.1)) - Standard pure managed assembly writer
- **Metadata Serialization** ([7.2](#7.2)) - Metadata table and heap creation
- **PE File Generation** ([7.3](#7.3)) - PE structure and sections
- **Method Bodies** ([4.2](#4.2)) - CilBody vs NativeBody distinction

---

**Primary Sources:**
- [src/DotNet/Writer/NativeModuleWriter.cs:1-850]()
- [src/DotNet/Writer/NativeModuleWriterOptions.cs:15-53]()
- [src/DotNet/Writer/ModuleWriterBase.cs:1-1972]()
- [src/DotNet/Writer/Metadata.cs:21-98]()

---

# Page: Build and Development

# Build and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Examples/Examples.csproj](Examples/Examples.csproj)
- [build.ps1](build.ps1)
- [src/dnlib.csproj](src/dnlib.csproj)

</details>



This page provides guidance for developers who want to build dnlib from source, understand its project configuration, or contribute to the project. It covers the project structure, build requirements, build scripts, and the CI/CD pipeline.

**Note**: This documentation is for developers working on dnlib itself. For information about using dnlib as a library in your applications, see [Getting Started](#2).

---

## Overview

dnlib is a single-project solution with the following key components:

- **`src/dnlib.csproj`**: Main library project
- **`Examples/Examples.csproj`**: Example applications demonstrating dnlib usage
- **`build.ps1`**: PowerShell build script that handles platform-specific build requirements
- **`.github/workflows/build.yml`**: GitHub Actions CI/CD configuration

The build system supports multiple target frameworks and handles special considerations for .NET Framework 3.5, which cannot be built using the `dotnet` CLI.

**Sources**: [src/dnlib.csproj:1-71](), [build.ps1:1-37](), [.github/workflows/build.yml:1-79]()

---

## Project Structure

### Target Frameworks

dnlib targets four different frameworks to maximize compatibility:

| Framework | Description | Availability |
|-----------|-------------|--------------|
| `net35` | .NET Framework 3.5 | Windows only, requires MSBuild |
| `net45` | .NET Framework 4.5 | Windows, Linux (with Mono) |
| `net6.0` | .NET 6.0 | Cross-platform |
| `netstandard2.0` | .NET Standard 2.0 | Maximum compatibility |

The `net35` target framework presents a special challenge: it cannot be built using `dotnet build` due to MSBuild limitations ([src/dnlib.csproj:9-10]()). This is handled automatically by the build script.

**Sources**: [src/dnlib.csproj:8-12]()

### Conditional Compilation

The project uses conditional compilation symbols for feature flags:

- **`THREAD_SAFE`**: Enabled by default unless `DnlibThreadSafe` is set to `false`. This adds thread-safety mechanisms throughout the library, resulting in a thread-safe build variant ([src/dnlib.csproj:7]()).
- **Custom symbols**: Additional symbols can be provided via `MoreDefineConstants` property ([src/dnlib.csproj:6]()).

The assembly name remains `dnlib` but the `AssemblyTitle` is modified to indicate thread-safety: `dnlib (thread safe)` ([src/dnlib.csproj:18]()).

**Sources**: [src/dnlib.csproj:6-7,18]()

### Dependencies

dnlib has minimal external dependencies:

```mermaid
graph TB
    dnlib["dnlib.csproj"]
    
    subgraph "Build-Time Dependencies"
        RefAsm["Microsoft.NETFramework.ReferenceAssemblies<br/>v1.0.3<br/>PrivateAssets"]
        SourceLink["Microsoft.SourceLink.GitHub<br/>v1.1.1<br/>PrivateAssets"]
    end
    
    subgraph "Runtime Dependencies (netstandard2.0 only)"
        ReflectionEmit["System.Reflection.Emit<br/>v4.7.0"]
        ReflectionEmitLW["System.Reflection.Emit.Lightweight<br/>v4.7.0"]
    end
    
    dnlib --> RefAsm
    dnlib --> SourceLink
    dnlib --> ReflectionEmit
    dnlib --> ReflectionEmitLW
```

**Diagram: dnlib Dependency Graph**

- **`Microsoft.NETFramework.ReferenceAssemblies`**: Provides reference assemblies for building against older .NET Framework versions on non-Windows platforms ([src/dnlib.csproj:62]()).
- **`Microsoft.SourceLink.GitHub`**: Enables Source Link support for debugging into dnlib source code from NuGet packages ([src/dnlib.csproj:63]()).
- **`System.Reflection.Emit` packages**: Required only for `netstandard2.0` target to provide reflection emit functionality ([src/dnlib.csproj:66-69]()).

All dependencies use `PrivateAssets="All"` to avoid propagating them to consuming projects.

**Sources**: [src/dnlib.csproj:61-69]()

### Assembly Signing and NuGet Configuration

dnlib assemblies are strong-named signed using `dnlib.snk` ([src/dnlib.csproj:45-46]()):

```xml
<AssemblyOriginatorKeyFile>..\dnlib.snk</AssemblyOriginatorKeyFile>
<SignAssembly>true</SignAssembly>
```

The NuGet package configuration includes:

- **Package ID**: `dnlib` ([src/dnlib.csproj:20]())
- **Version**: `4.5.0` ([src/dnlib.csproj:22]())
- **License**: MIT ([src/dnlib.csproj:26]())
- **Symbol Package**: `.snupkg` format with embedded source for debugging ([src/dnlib.csproj:35]())
- **Deterministic Build**: Enabled for reproducible builds ([src/dnlib.csproj:36]())

The package includes both `LICENSE.txt` and `README.md` files ([src/dnlib.csproj:57-58]()).

**Sources**: [src/dnlib.csproj:20-46,57-58]()

### Project Structure Diagram

```mermaid
graph TB
    Solution["dnlib Solution"]
    
    subgraph "Main Project"
        DnlibProj["src/dnlib.csproj<br/>Multi-target library"]
        DnlibCommon["DnlibCommon.props<br/>(optional shared settings)"]
        SnkFile["dnlib.snk<br/>(strong name key)"]
        
        DnlibProj -.imports.-> DnlibCommon
        DnlibProj -.uses.-> SnkFile
    end
    
    subgraph "Build Outputs"
        Net35["bin/Release/net35/dnlib.dll"]
        Net45["bin/Release/net45/dnlib.dll"]
        Net60["bin/Release/net6.0/dnlib.dll"]
        NetStd20["bin/Release/netstandard2.0/dnlib.dll"]
        Nupkg["bin/Release/dnlib.4.5.0.nupkg"]
        Snupkg["bin/Release/dnlib.4.5.0.snupkg"]
        
        DnlibProj --> Net35
        DnlibProj --> Net45
        DnlibProj --> Net60
        DnlibProj --> NetStd20
        DnlibProj --> Nupkg
        DnlibProj --> Snupkg
    end
    
    subgraph "Examples"
        ExamplesProj["Examples/Examples.csproj<br/>net6.0, net45"]
        ExamplesProj -.references.-> DnlibProj
    end
    
    Solution --> DnlibProj
    Solution --> ExamplesProj
```

**Diagram: dnlib Project Structure**

**Sources**: [src/dnlib.csproj:1-71](), [Examples/Examples.csproj:1-18]()

---

## Building from Source

### Prerequisites

To build dnlib, you need one of the following:

**Option A: MSBuild (Windows) - Full Support**
- Visual Studio 2019 or later, OR
- MSBuild 16.0 or later with .NET SDK
- Supports all target frameworks including `net35`

**Option B: .NET CLI (Cross-platform) - Limited Support**
- .NET SDK 6.0.100 or later
- Does NOT support `net35` target framework

The CI/CD pipeline uses .NET SDK version `6.0.100` ([.github/workflows/build.yml:22]()).

**Sources**: [build.ps1:13-16](), [.github/workflows/build.yml:22]()

### Build Script (build.ps1)

The `build.ps1` script automatically selects the appropriate build tool based on the platform:

```mermaid
flowchart TD
    Start["build.ps1 invoked"]
    
    CheckNoMsbuild{"NoMsbuild<br/>parameter?"}
    Start --> CheckNoMsbuild
    
    CheckWindows{"Running on<br/>Windows?"}
    CheckNoMsbuild -->|No| CheckWindows
    
    SetMsbuildTrue["useMsbuild = true"]
    SetMsbuildFalse["useMsbuild = false"]
    
    CheckWindows -->|Yes| SetMsbuildTrue
    CheckWindows -->|No| SetMsbuildFalse
    CheckNoMsbuild -->|Yes| SetMsbuildFalse
    
    CheckUseMsbuild{"useMsbuild<br/>== true?"}
    SetMsbuildTrue --> CheckUseMsbuild
    SetMsbuildFalse --> CheckUseMsbuild
    
    DisableNet35["Set NoTargetFrameworkNet35='true'"]
    EnableNet35["Set NoTargetFrameworkNet35=''"]
    
    CheckUseMsbuild -->|No| DisableNet35
    CheckUseMsbuild -->|Yes| EnableNet35
    
    MsbuildPath["MSBuild Build Path:<br/>1. msbuild -restore -t:Build<br/>2. msbuild -t:Pack"]
    DotnetPath["dotnet CLI Build Path:<br/>1. dotnet build<br/>2. dotnet pack"]
    
    EnableNet35 --> MsbuildPath
    DisableNet35 --> DotnetPath
    
    Success["Build Complete"]
    MsbuildPath --> Success
    DotnetPath --> Success
```

**Diagram: build.ps1 Execution Flow**

The script logic ([build.ps1:11-34]()):

1. **Determine build tool**: Uses MSBuild on Windows unless `-NoMsbuild` is specified ([build.ps1:13-16]())
2. **Configure net35**: Sets `NoTargetFrameworkNet35='true'` when using dotnet CLI ([build.ps1:18-21]())
3. **Build**: Runs `msbuild` or `dotnet build` with `Release` configuration ([build.ps1:24-31]())
4. **Pack**: Creates NuGet package using `msbuild -t:Pack` or `dotnet pack` ([build.ps1:26-33]())

**Sources**: [build.ps1:1-37]()

### Building Manually

**Using MSBuild (Windows)**:
```powershell
# Build all target frameworks including net35
msbuild -restore -t:Build -p:Configuration=Release

# Create NuGet package
msbuild -t:Pack -p:Configuration=Release src/dnlib.csproj
```

**Using .NET CLI (Cross-platform)**:
```powershell
# Build (excludes net35)
dotnet build -c Release

# Create NuGet package
dotnet pack -c Release src/dnlib.csproj
```

To explicitly exclude `net35` when using MSBuild:
```powershell
$env:NoTargetFrameworkNet35 = 'true'
msbuild -restore -t:Build -p:Configuration=Release
```

**Sources**: [build.ps1:24-33](), [src/dnlib.csproj:11-12]()

### Build Outputs

After a successful build, the following artifacts are generated:

- **Assemblies**: `src/bin/Release/{framework}/dnlib.dll`
- **NuGet Package**: `src/bin/Release/dnlib.{version}.nupkg`
- **Symbol Package**: `src/bin/Release/dnlib.{version}.snupkg`
- **XML Documentation**: `src/bin/Release/{framework}/dnlib.xml`

The symbol package (`.snupkg`) includes embedded source for debugging support ([src/dnlib.csproj:32-35]()).

**Sources**: [src/dnlib.csproj:31-35]()

---

## CI/CD Pipeline

### GitHub Actions Workflow

The CI/CD pipeline is defined in `.github/workflows/build.yml` and triggers on:

- **Push to master**: When code changes are pushed to the master branch
- **Pull requests**: When PRs target the master branch
- **Releases**: When a new release is published

The workflow excludes markdown files from triggering builds ([.github/workflows/build.yml:8,15]()).

**Sources**: [.github/workflows/build.yml:2-19]()

### Build Matrix

```mermaid
graph TB
    Trigger["Trigger: Push/PR/Release"]
    
    subgraph "Parallel Jobs"
        WindowsJob["build-windows<br/>runs-on: windows-latest"]
        UbuntuJob["build-ubuntu<br/>runs-on: ubuntu-latest"]
    end
    
    subgraph "Windows Build Steps"
        Win1["1. Checkout code"]
        Win2["2. Setup .NET SDK 6.0.100"]
        Win3["3. Find MSBuild using vswhere.exe"]
        Win4["4. Run build.ps1 (uses MSBuild)"]
        Win5["5. Copy *.nupkg to nuget_files/"]
        Win6["6. Upload artifact 'nupkg'"]
        Win7["7. Publish to nuget.org (if release)"]
        
        Win1 --> Win2 --> Win3 --> Win4 --> Win5 --> Win6 --> Win7
    end
    
    subgraph "Ubuntu Build Steps"
        Ubuntu1["1. Checkout code"]
        Ubuntu2["2. Setup .NET SDK 6.0.100"]
        Ubuntu3["3. Run build.ps1 (uses dotnet CLI)"]
        
        Ubuntu1 --> Ubuntu2 --> Ubuntu3
    end
    
    Trigger --> WindowsJob
    Trigger --> UbuntuJob
    
    WindowsJob --> Win1
    UbuntuJob --> Ubuntu1
```

**Diagram: GitHub Actions Build Pipeline**

The pipeline runs two parallel jobs:

#### build-windows Job

This is the primary build that produces NuGet packages ([.github/workflows/build.yml:25-62]()):

1. **Checkout**: Uses `actions/checkout@v3` ([.github/workflows/build.yml:30]())
2. **Setup .NET**: Installs .NET SDK 6.0.100 ([.github/workflows/build.yml:32-34]())
3. **Find MSBuild**: Uses `vswhere.exe` to locate MSBuild path and adds it to PATH ([.github/workflows/build.yml:36-41]())
4. **Build**: Executes `build.ps1` which uses MSBuild to build all target frameworks ([.github/workflows/build.yml:41]())
5. **Prepare Artifacts**: Copies `.nupkg` and `.snupkg` files to `nuget_files/` directory ([.github/workflows/build.yml:43-48]())
6. **Upload Artifacts**: Uploads NuGet packages as workflow artifacts (only on master or tags) ([.github/workflows/build.yml:50-55]())
7. **Publish to NuGet**: Publishes packages to nuget.org (only on release tags) ([.github/workflows/build.yml:57-62]())

#### build-ubuntu Job

This job verifies cross-platform compatibility ([.github/workflows/build.yml:65-78]()):

1. **Checkout**: Uses `actions/checkout@v3` ([.github/workflows/build.yml:70]())
2. **Setup .NET**: Installs .NET SDK 6.0.100 ([.github/workflows/build.yml:72-74]())
3. **Build**: Executes `build.ps1` which automatically uses dotnet CLI (excludes net35) ([.github/workflows/build.yml:76-78]())

This job does not produce artifacts but ensures the library builds correctly on Linux.

**Sources**: [.github/workflows/build.yml:25-78]()

### NuGet Publishing Process

The NuGet publishing step ([.github/workflows/build.yml:57-62]()) only executes when:

- A git tag starting with `refs/tags/` is pushed (typically version tags like `v4.5.0`)
- The condition `startsWith(github.ref, 'refs/tags/')` is true ([.github/workflows/build.yml:58]())

The process:

1. Downloads `nuget.exe` from the official distribution ([.github/workflows/build.yml:61]())
2. Pushes all `.nupkg` files from `src/bin/Release/` to nuget.org ([.github/workflows/build.yml:62]())
3. Uses the `NUGET_APIKEY` secret for authentication ([.github/workflows/build.yml:62]())

**Sources**: [.github/workflows/build.yml:57-62]()

### Deterministic Builds

dnlib supports deterministic builds for reproducible artifacts ([src/dnlib.csproj:36,52-54]()):

- **`Deterministic=true`**: Enables deterministic compilation ([src/dnlib.csproj:36]())
- **`ContinuousIntegrationBuild=true`**: Set automatically when `GITHUB_ACTIONS=true` ([src/dnlib.csproj:52-54]())
- **SourceLink**: Embeds git commit information and source links ([src/dnlib.csproj:32-33]())

This ensures that the same source code produces byte-identical outputs, which is important for security and verification.

**Sources**: [src/dnlib.csproj:32-36,52-54]()

---

## Development Environment Setup

### Recommended Setup

For dnlib development, the recommended setup is:

1. **Visual Studio 2019 or later** on Windows for full framework support
2. **Visual Studio Code** with C# extension for cross-platform development (limited to net45, net6.0, netstandard2.0)
3. **.NET SDK 6.0.100 or later** installed

### Running Examples

The `Examples` project demonstrates dnlib usage ([Examples/Examples.csproj:1-18]()):

```powershell
# Build examples
dotnet build Examples/Examples.csproj

# Run examples (net6.0)
dotnet run --project Examples/Examples.csproj --framework net6.0
```

The Examples project references dnlib via project reference ([Examples/Examples.csproj:11]()).

**Sources**: [Examples/Examples.csproj:1-18]()

### Testing Thread-Safe Build

To build the thread-safe variant locally:

```powershell
# Thread-safe is enabled by default
msbuild -p:Configuration=Release

# Or explicitly disable it
msbuild -p:Configuration=Release -p:DnlibThreadSafe=false
```

The `THREAD_SAFE` symbol is added automatically unless disabled ([src/dnlib.csproj:7]()).

**Sources**: [src/dnlib.csproj:7,18]()

---

## Summary

The dnlib build system is designed for flexibility across platforms while maintaining support for legacy frameworks:

- **Multi-target**: Supports net35, net45, net6.0, and netstandard2.0
- **Platform-aware**: Automatically selects MSBuild (Windows) or dotnet CLI (cross-platform)
- **CI/CD**: Automated builds on Windows and Ubuntu with NuGet publishing
- **Deterministic**: Reproducible builds with SourceLink support
- **Thread-safe variant**: Conditional compilation for thread-safe builds

For contribution guidelines and code structure, see the individual subsystem documentation in sections 3-8.

**Sources**: [src/dnlib.csproj:1-71](), [build.ps1:1-37](), [.github/workflows/build.yml:1-79]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Examples/Examples.csproj](Examples/Examples.csproj)
- [build.ps1](build.ps1)
- [src/dnlib.csproj](src/dnlib.csproj)

</details>



## Purpose and Scope

This document describes the dnlib project configuration, including target frameworks, conditional compilation symbols, dependencies, and build settings. It covers the structure of `dnlib.csproj` and how the project is organized for multi-targeting and NuGet packaging.

For information about building dnlib from source, see [Building from Source](#9.2). For CI/CD pipeline details, see [CI/CD Pipeline](#9.3).

---

## Project File Overview

The dnlib library is defined by a single project file located at [src/dnlib.csproj](). The project uses the modern SDK-style project format and imports shared configuration from `DnlibCommon.props` when available [src/dnlib.csproj:3]().

```mermaid
graph TB
    DnlibCommon["DnlibCommon.props<br/>(Optional shared config)"]
    DnlibCsproj["dnlib.csproj<br/>Main project file"]
    DnlibSnk["dnlib.snk<br/>Strong name key"]
    
    DnlibCommon -.->|"Import (if exists)"| DnlibCsproj
    DnlibSnk -.->|"Signs assembly"| DnlibCsproj
    
    DnlibCsproj --> NetStandard20["netstandard2.0 build"]
    DnlibCsproj --> Net45["net45 build"]
    DnlibCsproj --> Net60["net6.0 build"]
    DnlibCsproj --> Net35["net35 build<br/>(conditional)"]
    
    NetStandard20 --> NuGetPackage["dnlib.nupkg"]
    Net45 --> NuGetPackage
    Net60 --> NuGetPackage
    Net35 --> NuGetPackage
```

**Sources:** [src/dnlib.csproj:1-71]()

---

## Target Frameworks

dnlib supports multiple target frameworks to ensure compatibility across different .NET runtime versions [src/dnlib.csproj:8]().

### Framework Matrix

| Framework | Purpose | Availability |
|-----------|---------|--------------|
| `netstandard2.0` | Cross-platform compatibility with .NET Core 2.0+ and .NET Framework 4.6.1+ | Always included |
| `net45` | .NET Framework 4.5+ compatibility | Always included |
| `net6.0` | Modern .NET 6+ support | Always included |
| `net35` | Legacy .NET Framework 3.5 support | Conditional - excluded when building with `dotnet` CLI |

**Sources:** [src/dnlib.csproj:8-12]()

### .NET 3.5 Conditional Targeting

The `net35` target framework is conditionally excluded when building with the `dotnet` CLI because MSBuild SDK cannot properly target .NET Framework 3.5 [src/dnlib.csproj:9-10]().

```mermaid
flowchart TD
    BuildStart["Build Process Starts"]
    CheckMSBuildType{"MSBuildRuntimeType<br/>== 'Core'?"}
    CheckOverride{"NoTargetFrameworkNet35<br/>property set?"}
    
    BuildStart --> CheckMSBuildType
    CheckMSBuildType -->|"Yes (dotnet CLI)"| SetFlag["NoTargetFrameworkNet35 = true"]
    CheckMSBuildType -->|"No (MSBuild.exe)"| CheckOverride
    SetFlag --> CheckOverride
    
    CheckOverride -->|"true"| ExcludeNet35["Exclude net35 from<br/>TargetFrameworks"]
    CheckOverride -->|"false or unset"| IncludeNet35["Include net35 in<br/>TargetFrameworks"]
    
    ExcludeNet35 --> FinalFrameworks["Final: netstandard2.0;net45;net6.0"]
    IncludeNet35 --> FinalFrameworksWithNet35["Final: netstandard2.0;net45;net6.0;net35"]
```

**Sources:** [src/dnlib.csproj:11-12](), [build.ps1:11-21]()

The `build.ps1` script handles this by setting `NoTargetFrameworkNet35` when not using MSBuild [build.ps1:18-21]().

---

## Conditional Compilation Symbols

The project defines compilation symbols that control feature availability and code paths.

### Primary Symbols

| Symbol | Purpose | Control Property |
|--------|---------|------------------|
| `THREAD_SAFE` | Enables thread-safe implementations with locking mechanisms | `DnlibThreadSafe` property (default: enabled) |
| Custom symbols | Additional user-defined symbols | `MoreDefineConstants` property |

**Sources:** [src/dnlib.csproj:6-7]()

### Thread Safety Configuration

The `THREAD_SAFE` symbol is defined by default unless explicitly disabled by setting `DnlibThreadSafe` to `false` [src/dnlib.csproj:7]().

```mermaid
graph LR
    DefineConstants["DefineConstants<br/>property"]
    MoreDefineConstants["MoreDefineConstants<br/>(user-defined)"]
    DnlibThreadSafe{"DnlibThreadSafe<br/>!= 'false'?"}
    
    MoreDefineConstants -->|"Appended"| DefineConstants
    DnlibThreadSafe -->|"Yes (default)"| AddThreadSafe["Add 'THREAD_SAFE'<br/>to DefineConstants"]
    DnlibThreadSafe -->|"No"| DefineConstants
    AddThreadSafe --> DefineConstants
    
    DefineConstants --> CompilationProcess["Compilation Process"]
```

When `THREAD_SAFE` is defined, the assembly title includes "(thread safe)" suffix [src/dnlib.csproj:18]().

**Sources:** [src/dnlib.csproj:6-7, 18]()

---

## Dependencies

dnlib has minimal external dependencies to reduce the library footprint and avoid version conflicts.

### Build-Time Dependencies

These dependencies are marked as `PrivateAssets="All"` and do not appear in consuming projects:

| Package | Version | Purpose | Target Framework |
|---------|---------|---------|------------------|
| `Microsoft.NETFramework.ReferenceAssemblies` | 1.0.3 | Enables building .NET Framework targets on non-Windows platforms | All |
| `Microsoft.SourceLink.GitHub` | 1.1.1 | Embeds source code repository information for debugging | All |

**Sources:** [src/dnlib.csproj:62-63]()

### Runtime Dependencies

These dependencies are included only for specific target frameworks:

| Package | Version | Purpose | Target Framework |
|---------|---------|---------|------------------|
| `System.Reflection.Emit` | 4.7.0 | Provides reflection emit APIs | `netstandard2.0` only |
| `System.Reflection.Emit.Lightweight` | 4.7.0 | Provides lightweight code generation APIs | `netstandard2.0` only |

**Sources:** [src/dnlib.csproj:66-69]()

```mermaid
graph TB
    subgraph "All Target Frameworks"
        MSBuildRef["Microsoft.NETFramework.ReferenceAssemblies<br/>PrivateAssets='All'"]
        SourceLink["Microsoft.SourceLink.GitHub<br/>PrivateAssets='All'"]
    end
    
    subgraph "netstandard2.0 Only"
        ReflectionEmit["System.Reflection.Emit<br/>v4.7.0"]
        ReflectionEmitLW["System.Reflection.Emit.Lightweight<br/>v4.7.0"]
    end
    
    DnlibCsproj["dnlib.csproj"]
    
    DnlibCsproj -.->|"Build-time only"| MSBuildRef
    DnlibCsproj -.->|"Build-time only"| SourceLink
    DnlibCsproj -->|"Runtime dependency"| ReflectionEmit
    DnlibCsproj -->|"Runtime dependency"| ReflectionEmitLW
```

**Sources:** [src/dnlib.csproj:56-69]()

---

## Package Metadata Configuration

The project file includes extensive metadata for NuGet package generation.

### Core Package Properties

| Property | Value | Line Reference |
|----------|-------|----------------|
| `PackageId` | `dnlib` | [src/dnlib.csproj:20]() |
| `Version` | `4.5.0` | [src/dnlib.csproj:22]() |
| `Authors` | `0xd4d` | [src/dnlib.csproj:24]() |
| `PackageLicenseExpression` | `MIT` | [src/dnlib.csproj:26]() |
| `Description` | "Reads and writes .NET assemblies and modules" | [src/dnlib.csproj:14]() |

**Sources:** [src/dnlib.csproj:14-28]()

### Package Tags

The package includes searchable tags for NuGet discovery [src/dnlib.csproj:28]():

```
dotnet;assembly;module;reader;writer;PDB;PortablePdb;WindowsPdb;IL;CIL;MSIL;metadata
```

### Symbol Package Generation

dnlib generates symbol packages (`.snupkg`) for debugging support:

- `IncludeSymbols`: `true` [src/dnlib.csproj:34]()
- `SymbolPackageFormat`: `snupkg` [src/dnlib.csproj:35]()
- `PublishRepositoryUrl`: `true` [src/dnlib.csproj:32]()
- `EmbedUntrackedSources`: `true` [src/dnlib.csproj:33]()

**Sources:** [src/dnlib.csproj:32-35]()

---

## Build Configuration

### Compiler Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| `LangVersion` | `latest` | Uses latest C# language features [src/dnlib.csproj:48]() |
| `AllowUnsafeBlocks` | `true` | Enables `unsafe` code for performance-critical sections [src/dnlib.csproj:49]() |
| `AnalysisLevel` | `latest` | Enables latest code analyzers [src/dnlib.csproj:29]() |
| `Features` | `strict;nullablePublicOnly` | Strict mode with nullable reference types on public API only [src/dnlib.csproj:30]() |

**Sources:** [src/dnlib.csproj:29-30, 48-49]()

### Documentation Generation

XML documentation is automatically generated during build [src/dnlib.csproj:31]():

```mermaid
flowchart LR
    CompilerProcess["C# Compiler"]
    GenerateDocFile["GenerateDocumentationFile<br/>= true"]
    XMLDoc["dnlib.xml<br/>(output)"]
    NuGetPack["NuGet Pack"]
    FinalPackage["dnlib.nupkg<br/>(includes XML doc)"]
    
    GenerateDocFile --> CompilerProcess
    CompilerProcess --> XMLDoc
    XMLDoc --> NuGetPack
    NuGetPack --> FinalPackage
```

**Sources:** [src/dnlib.csproj:31]()

### Strong Name Signing

All dnlib assemblies are strong-name signed using a key file:

- **Key File**: `dnlib.snk` located in the parent directory [src/dnlib.csproj:45]()
- **SignAssembly**: `true` [src/dnlib.csproj:46]()

```mermaid
graph LR
    AssemblyOriginatorKeyFile["AssemblyOriginatorKeyFile<br/>= '../dnlib.snk'"]
    SignAssembly["SignAssembly<br/>= true"]
    BuildProcess["Build Process"]
    SignedAssembly["dnlib.dll<br/>(Strong-named)"]
    
    AssemblyOriginatorKeyFile --> BuildProcess
    SignAssembly --> BuildProcess
    BuildProcess --> SignedAssembly
```

**Sources:** [src/dnlib.csproj:45-46]()

### Deterministic Builds

Deterministic builds ensure identical binaries when built from the same source:

- **Deterministic**: `true` [src/dnlib.csproj:36]()
- **ContinuousIntegrationBuild**: `true` when building in GitHub Actions [src/dnlib.csproj:52-54]()

```mermaid
flowchart TD
    CheckGitHub{"GITHUB_ACTIONS<br/>== 'true'?"}
    SetCI["ContinuousIntegrationBuild = true"]
    DeterministicTrue["Deterministic = true<br/>(always)"]
    
    CheckGitHub -->|"Yes"| SetCI
    CheckGitHub -->|"No"| DeterministicTrue
    SetCI --> DeterministicTrue
    
    DeterministicTrue --> DeterministicBuild["Deterministic Build<br/>(reproducible binaries)"]
```

When `ContinuousIntegrationBuild` is enabled, the compiler embeds source paths relative to the repository root rather than absolute paths, ensuring builds are reproducible across different machines.

**Sources:** [src/dnlib.csproj:36, 52-54]()

---

## File Inclusions

The project includes additional files in the NuGet package:

| File | Source | Purpose | Package Path |
|------|--------|---------|--------------|
| `LICENSE.txt` | `../LICENSE.txt` | MIT license text | Root of package |
| `README.md` | `../README.md` | Project documentation | Linked in project (not packed) |

**Sources:** [src/dnlib.csproj:57-58]()

---

## Assembly Title Customization

The assembly title changes based on whether `THREAD_SAFE` is defined:

```mermaid
flowchart LR
    BaseTitle["AssemblyTitle<br/>= 'dnlib'"]
    CheckThreadSafe{"THREAD_SAFE<br/>defined?"}
    AddSuffix["AssemblyTitle<br/>+= ' (thread safe)'"]
    FinalTitle["Final AssemblyTitle"]
    
    BaseTitle --> CheckThreadSafe
    CheckThreadSafe -->|"Yes"| AddSuffix
    CheckThreadSafe -->|"No"| FinalTitle
    AddSuffix --> FinalTitle
```

- **Default**: `dnlib`
- **With THREAD_SAFE**: `dnlib (thread safe)`

**Sources:** [src/dnlib.csproj:17-18]()

---

## Summary

The dnlib project structure is designed for:

1. **Multi-targeting**: Supports .NET Framework 3.5-4.5+, .NET Standard 2.0, and .NET 6+ with conditional targeting logic
2. **Minimal dependencies**: Only essential runtime dependencies (Reflection.Emit for .NET Standard 2.0)
3. **Configurability**: Thread safety can be toggled via `DnlibThreadSafe` property
4. **Distribution**: Generates signed NuGet packages with symbols, documentation, and deterministic builds
5. **Modern tooling**: Uses latest C# features, code analysis, and SourceLink integration

The project configuration balances broad compatibility with modern development practices.

**Sources:** [src/dnlib.csproj:1-71](), [build.ps1:1-37]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Examples/Examples.csproj](Examples/Examples.csproj)
- [build.ps1](build.ps1)
- [src/dnlib.csproj](src/dnlib.csproj)

</details>



This document explains how to build the dnlib library from source code. It covers the build script, build tool options (MSBuild vs dotnet CLI), target framework considerations, and common build configurations. For information about the project file structure and configuration, see [Project Structure](#9.1). For information about the automated CI/CD process, see [CI/CD Pipeline](#9.3).

## Purpose and Scope

This guide is intended for developers who want to:
- Build dnlib locally for development or debugging
- Modify the source code and test changes
- Understand the build options and target framework handling
- Package custom builds

The primary build mechanism is the `build.ps1` PowerShell script, which handles the complexity of building multiple target frameworks across different platforms.

---

## Prerequisites

Building dnlib requires the following tools installed on your system:

| Component | Version | Purpose |
|-----------|---------|---------|
| .NET SDK | 6.0.100 or later | Required for building all target frameworks except net35 |
| MSBuild | Visual Studio 2017+ | Required for building net35 target framework (Windows only) |
| PowerShell | Core or Desktop | Required to run build.ps1 script |

**Platform-Specific Requirements:**

- **Windows**: MSBuild is available through Visual Studio installation. The build process can target all four frameworks: `net35`, `net45`, `net6.0`, and `netstandard2.0`.
- **Linux/macOS**: Only dotnet CLI is available, which cannot build `net35`. The build automatically excludes this target framework.

**Sources:** [src/dnlib.csproj:8-12](), [.github/workflows/build.yml:22](), [build.ps1:1-37]()

---

## Build Methods

### Build Method Selection

The `build.ps1` script automatically selects the appropriate build tool based on the platform and available tools:

```mermaid
flowchart TD
    Start["build.ps1 Execution"] --> CheckNoMsbuild{"NoMsbuild parameter set?"}
    CheckNoMsbuild -->|Yes| UseDotnet["Use dotnet CLI"]
    CheckNoMsbuild -->|No| CheckPlatform{"Platform check"}
    
    CheckPlatform -->|Windows or null| UseMsbuild["Use MSBuild"]
    CheckPlatform -->|Linux/macOS| UseDotnet
    
    UseMsbuild --> SetNet35Env["env:NoTargetFrameworkNet35 = ''"]
    UseDotnet --> DisableNet35["env:NoTargetFrameworkNet35 = 'true'"]
    
    SetNet35Env --> MsbuildRestore["msbuild -v:m -restore -t:Build"]
    MsbuildRestore --> MsbuildPack["msbuild -v:m -t:Pack"]
    MsbuildPack --> Complete["Build Complete"]
    
    DisableNet35 --> DotnetBuild["dotnet build -v:m"]
    DotnetBuild --> DotnetPack["dotnet pack -v:m"]
    DotnetPack --> Complete
    
    Complete --> Outputs["Outputs:<br/>bin/Release/{tfm}/dnlib.dll<br/>bin/Release/*.nupkg"]
```

**Diagram: Build Tool Selection Logic**

**Sources:** [build.ps1:13-34]()

---

### Using build.ps1 (Recommended)

The simplest way to build dnlib is using the provided PowerShell script:

```powershell
# Build with default settings (uses MSBuild on Windows)
.\build.ps1

# Build using only dotnet CLI (excludes net35)
.\build.ps1 -NoMsbuild
```

The script performs the following operations:

1. **Environment Setup**: Sets `NoTargetFrameworkNet35` environment variable based on build tool availability [build.ps1:11-21]()
2. **Restore & Build**: Restores NuGet packages and builds all target frameworks [build.ps1:24-33]()
3. **Pack**: Creates NuGet packages (`.nupkg` and `.snupkg`) [build.ps1:26, 32]()
4. **Cleanup**: Resets environment variables [build.ps1:36]()

**Build Outputs:**
- Compiled assemblies: `src/bin/Release/{net35|net45|net6.0|netstandard2.0}/dnlib.dll`
- NuGet package: `src/bin/Release/dnlib.{version}.nupkg`
- Symbol package: `src/bin/Release/dnlib.{version}.snupkg`

**Sources:** [build.ps1:1-37]()

---

### Using MSBuild Directly

MSBuild can build all target frameworks including `net35`. This is the method used by the CI pipeline on Windows.

```powershell
# Restore and build all projects
msbuild -v:m -restore -t:Build -p:Configuration=Release

# Create NuGet package
msbuild -v:m -t:Pack -p:Configuration=Release src/dnlib.csproj
```

**MSBuild Command Options:**

| Flag | Description |
|------|-------------|
| `-v:m` | Minimal verbosity (also available: `q`, `n`, `d`, `diag`) |
| `-restore` | Automatically restore NuGet packages before build |
| `-t:Build` | Execute Build target |
| `-t:Pack` | Execute Pack target to create NuGet package |
| `-p:Configuration=Release` | Set Configuration property to Release |

**Finding MSBuild on Windows:**

The CI workflow locates MSBuild using `vswhere.exe` [.github/workflows/build.yml:39]():

```powershell
$msbuildPath = Split-Path (& "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" `
    -latest -requires Microsoft.Component.MSBuild `
    -find MSBuild\Current\Bin\amd64\MSBuild.exe | Select-Object -First 1) -Parent
$env:PATH = $msbuildPath + ';' + $env:PATH
```

**Sources:** [build.ps1:24-27](), [.github/workflows/build.yml:36-41]()

---

### Using dotnet CLI

The dotnet CLI provides cross-platform build capability but cannot build the `net35` target framework due to MSBuild limitations [src/dnlib.csproj:9-10]().

```powershell
# Set environment variable to exclude net35
$env:NoTargetFrameworkNet35 = 'true'

# Build all compatible target frameworks
dotnet build -v:m -c Release

# Create NuGet package
dotnet pack -v:m -c Release src/dnlib.csproj

# Cleanup
$env:NoTargetFrameworkNet35 = ''
```

**Why net35 Cannot Be Built with dotnet CLI:**

The .NET SDK (dotnet CLI) runs on .NET Core/5+, which cannot load the .NET Framework 3.5 reference assemblies required for compilation. This is documented in [src/dnlib.csproj:9-10]():

```xml
<!-- It's not possible to target .NET Framework 3.5 when using dotnet build
     https://github.com/Microsoft/msbuild/issues/1333 -->
```

**Sources:** [build.ps1:29-33](), [src/dnlib.csproj:9-12]()

---

## Target Framework Configuration

### Target Framework Table

The project supports four target frameworks with conditional compilation:

| Framework | TFM | Minimum Runtime | Build Tool | Thread-Safe Mode |
|-----------|-----|-----------------|------------|------------------|
| .NET Framework 3.5 | `net35` | CLR 2.0 | MSBuild only | Configurable via `DnlibThreadSafe` |
| .NET Framework 4.5 | `net45` | CLR 4.0 | MSBuild or dotnet | Configurable via `DnlibThreadSafe` |
| .NET 6.0 | `net6.0` | .NET 6.0+ | MSBuild or dotnet | Configurable via `DnlibThreadSafe` |
| .NET Standard 2.0 | `netstandard2.0` | .NET Core 2.0+ / .NET Framework 4.6.1+ | MSBuild or dotnet | Configurable via `DnlibThreadSafe` |

**Target Framework Selection Logic:**

```mermaid
flowchart LR
    ProjectLoad["Load dnlib.csproj"] --> BaseTargets["Base Targets:<br/>netstandard2.0, net45, net6.0"]
    BaseTargets --> CheckNet35Env{"NoTargetFrameworkNet35<br/>environment variable"}
    
    CheckNet35Env -->|"not set or 'false'"| AddNet35["Add net35 target"]
    CheckNet35Env -->|"'true'"| SkipNet35["Skip net35 target"]
    
    AddNet35 --> FinalTargets1["Target Frameworks:<br/>netstandard2.0, net45,<br/>net6.0, net35"]
    SkipNet35 --> FinalTargets2["Target Frameworks:<br/>netstandard2.0, net45, net6.0"]
    
    FinalTargets1 --> Build["Build Process"]
    FinalTargets2 --> Build
```

**Diagram: Target Framework Selection**

The conditional logic is implemented in [src/dnlib.csproj:8-12]():

```xml
<TargetFrameworks>netstandard2.0;net45;net6.0</TargetFrameworks>
<!-- It's not possible to target .NET Framework 3.5 when using dotnet build -->
<NoTargetFrameworkNet35 Condition=" '$(NoTargetFrameworkNet35)' == '' AND '$(MSBuildRuntimeType)' == 'Core' ">true</NoTargetFrameworkNet35>
<TargetFrameworks Condition=" '$(NoTargetFrameworkNet35)' != 'true' ">$(TargetFrameworks);net35</TargetFrameworks>
```

**Sources:** [src/dnlib.csproj:8-12](), [build.ps1:11, 20]()

---

### Framework-Specific Dependencies

Some target frameworks require additional NuGet packages:

**netstandard2.0 Dependencies** [src/dnlib.csproj:66-69]():
- `System.Reflection.Emit` (4.7.0): Required for dynamic code generation on .NET Core
- `System.Reflection.Emit.Lightweight` (4.7.0): Required for lightweight dynamic method support

**All Frameworks** [src/dnlib.csproj:62-63]():
- `Microsoft.NETFramework.ReferenceAssemblies` (1.0.3): Provides reference assemblies for targeting .NET Framework on non-Windows platforms
- `Microsoft.SourceLink.GitHub` (1.1.1): Enables source debugging through SourceLink

**Sources:** [src/dnlib.csproj:61-69]()

---

## Build Configuration Options

### Thread-Safe Mode

By default, dnlib builds with thread-safe collections enabled via the `THREAD_SAFE` compilation symbol. This can be controlled through the `DnlibThreadSafe` MSBuild property:

```powershell
# Build without thread-safety (slight performance improvement)
msbuild -p:Configuration=Release -p:DnlibThreadSafe=false src/dnlib.csproj

# Or with dotnet CLI
dotnet build -c Release -p:DnlibThreadSafe=false src/dnlib.csproj
```

The thread-safe configuration affects the assembly title [src/dnlib.csproj:18]():
```xml
<AssemblyTitle Condition="$(DefineConstants.Contains(THREAD_SAFE))">$(AssemblyTitle) (thread safe)</AssemblyTitle>
```

**Sources:** [src/dnlib.csproj:7, 18]()

---

### Debug vs Release Configuration

The build script defaults to `Release` configuration [build.ps1:5](). For local development, you may want to use `Debug`:

```powershell
# Debug build with MSBuild
msbuild -v:m -restore -t:Build -p:Configuration=Debug

# Debug build with dotnet CLI
dotnet build -v:m -c Debug
```

**Configuration Differences:**

| Setting | Debug | Release |
|---------|-------|---------|
| Optimizations | Disabled | Enabled |
| Debug Symbols | Full | Embedded |
| Defines | `DEBUG;TRACE` | `TRACE` |
| Documentation XML | Generated | Generated |

**Sources:** [build.ps1:5]()

---

### Deterministic Builds

The project is configured for deterministic builds when running in CI environments [src/dnlib.csproj:52-54]():

```xml
<PropertyGroup Condition="'$(GITHUB_ACTIONS)' == 'true'">
  <ContinuousIntegrationBuild>true</ContinuousIntegrationBuild>
</PropertyGroup>
```

This ensures that identical source code produces byte-for-byte identical binaries, which is important for reproducible builds. The `Deterministic` property is always enabled [src/dnlib.csproj:36]().

**Sources:** [src/dnlib.csproj:36, 52-54]()

---

## Build Outputs and Artifacts

### Output Directory Structure

After a successful build, the output directory structure is:

```
src/bin/
└── Release/
    ├── net35/
    │   └── dnlib.dll
    ├── net45/
    │   └── dnlib.dll
    ├── net6.0/
    │   └── dnlib.dll
    ├── netstandard2.0/
    │   └── dnlib.dll
    ├── dnlib.4.5.0.nupkg
    └── dnlib.4.5.0.snupkg
```

**Artifact Types:**

```mermaid
flowchart TD
    Build["Build Complete"] --> Assemblies["Compiled Assemblies"]
    Build --> Packages["NuGet Packages"]
    
    Assemblies --> Net35["net35/dnlib.dll"]
    Assemblies --> Net45["net45/dnlib.dll"]
    Assemblies --> Net60["net6.0/dnlib.dll"]
    Assemblies --> NetStd["netstandard2.0/dnlib.dll"]
    
    Packages --> Nupkg["dnlib.{version}.nupkg<br/>(library package)"]
    Packages --> Snupkg["dnlib.{version}.snupkg<br/>(symbol package)"]
    
    Net35 --> Uses1["Used by:<br/>.NET Framework 3.5+ apps"]
    Net45 --> Uses2["Used by:<br/>.NET Framework 4.5+ apps"]
    Net60 --> Uses3["Used by:<br/>.NET 6+ apps"]
    NetStd --> Uses4["Used by:<br/>.NET Core 2.0+<br/>.NET Framework 4.6.1+"]
    
    Nupkg --> Contains["Contains:<br/>All four assemblies<br/>+ dependencies"]
    Snupkg --> ContainsSym["Contains:<br/>PDB symbols<br/>+ source files"]
```

**Diagram: Build Output Artifacts**

**Sources:** [build.ps1:24-33](), [src/dnlib.csproj:8-12, 34-35]()

---

### Strong Name Signing

All assemblies are signed with a strong name key [src/dnlib.csproj:45-46]():

```xml
<AssemblyOriginatorKeyFile>..\dnlib.snk</AssemblyOriginatorKeyFile>
<SignAssembly>true</SignAssembly>
```

The strong name key file (`dnlib.snk`) must be present in the repository root. This enables:
- Assembly identity verification
- Installation in the Global Assembly Cache (GAC)
- Partial trust scenarios in .NET Framework

**Sources:** [src/dnlib.csproj:45-46]()

---

## Troubleshooting

### Common Build Issues

**Issue: "Project targets framework '.NETFramework,Version=v3.5' which is not installed"**

**Cause:** Building with dotnet CLI on a system without .NET Framework 3.5 installed.

**Solution:** 
```powershell
# Use the -NoMsbuild flag to skip net35
.\build.ps1 -NoMsbuild

# Or set environment variable
$env:NoTargetFrameworkNet35 = 'true'
dotnet build -c Release
```

---

**Issue: "MSBuild not found in PATH"**

**Cause:** MSBuild is not accessible when running on Windows.

**Solution:**
- Install Visual Studio 2017 or later with ".NET desktop development" workload
- Or use the -NoMsbuild flag to use dotnet CLI instead
- Or add MSBuild to PATH manually:
```powershell
$env:PATH = "C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin;$env:PATH"
```

---

**Issue: "Package restore failed for 'Microsoft.NETFramework.ReferenceAssemblies'"**

**Cause:** NuGet package source is not configured or network issues.

**Solution:**
```powershell
# Restore packages explicitly first
dotnet restore

# Then build
dotnet build -c Release
```

---

**Issue: "dnlib.snk not found"**

**Cause:** Strong name key file is missing from the repository root.

**Solution:** The `dnlib.snk` file should be present in the repository. If missing, either:
- Clone the repository again
- Or disable strong name signing temporarily by setting `<SignAssembly>false</SignAssembly>` in `dnlib.csproj`

---

### Build Performance Tips

1. **Parallel Builds**: MSBuild builds projects in parallel by default. Use `-m:1` to disable if needed:
   ```powershell
   msbuild -m:1 -p:Configuration=Release
   ```

2. **Incremental Builds**: After the first build, subsequent builds are faster due to incremental compilation. Use `-t:Rebuild` to force a clean build:
   ```powershell
   msbuild -t:Rebuild -p:Configuration=Release
   ```

3. **Skip Package Creation**: If you only need the assemblies:
   ```powershell
   msbuild -t:Build -p:Configuration=Release  # Omit -t:Pack
   ```

**Sources:** [build.ps1:24-27]()

---

## Building Examples

The `Examples` project demonstrates dnlib usage and can be built alongside the main library:

```powershell
# Build both dnlib and examples
msbuild -v:m -restore -t:Build -p:Configuration=Release

# Or with dotnet CLI (excludes net35)
dotnet build -v:m -c Release
```

The Examples project references dnlib via project reference [Examples/Examples.csproj:11]():
```xml
<ProjectReference Include="..\src\dnlib.csproj" />
```

The Examples project targets `net6.0` and `net45` [Examples/Examples.csproj:4](), making it compatible with both modern and legacy .NET Framework applications.

**Sources:** [Examples/Examples.csproj:1-18]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Examples/Examples.csproj](Examples/Examples.csproj)
- [build.ps1](build.ps1)
- [src/dnlib.csproj](src/dnlib.csproj)

</details>



## Purpose and Scope

This page documents dnlib's continuous integration and continuous deployment (CI/CD) infrastructure, which automates building, testing, and publishing the library. The pipeline uses GitHub Actions to build the project on multiple platforms, generate NuGet packages, and automatically publish releases.

For information about the project structure and build configuration, see [Project Structure](#9.1). For details on building locally from source, see [Building from Source](#9.2).

---

## Overview

The dnlib CI/CD pipeline is implemented using **GitHub Actions** and consists of two primary jobs:

1. **Windows Build Job** - Builds all target frameworks (including .NET Framework 3.5) using MSBuild, generates NuGet packages, and publishes to nuget.org on tagged releases
2. **Ubuntu Build Job** - Validates cross-platform compatibility by building on Linux using the .NET CLI (excludes .NET Framework 3.5)

The pipeline is triggered on:
- Pushes to the `master` branch (excluding Markdown-only changes)
- Pull requests targeting `master`
- Release events (when a GitHub release is published)

**Sources:** [.github/workflows/build.yml:1-79]()

---

## Workflow Configuration

### Workflow Definition

The workflow is defined in `.github/workflows/build.yml` and uses the following environment configuration:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| Workflow Name | `GitHub CI` | Display name in GitHub Actions UI |
| Dotnet SDK Version | `6.0.100` | Required SDK version for building |
| Trigger Paths | `src/**`, `Examples/**`, `.github/workflows/**` | Only rebuild when relevant files change |

The workflow excludes Markdown files (`!**/*.md`) from triggering builds to avoid unnecessary CI runs for documentation-only changes.

**Sources:** [.github/workflows/build.yml:1-23]()

---

## Build Jobs Architecture

```mermaid
flowchart TB
    subgraph Triggers["Workflow Triggers"]
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
        Release["GitHub Release"]
    end
    
    subgraph WindowsJob["build-windows Job"]
        WinCheckout["Checkout Code"]
        WinSetupDotnet["Setup .NET 6.0.100"]
        WinLocateMSBuild["Locate MSBuild via vswhere"]
        WinRunBuild["Execute build.ps1"]
        WinCopyArtifacts["Copy *.nupkg to nuget_files"]
        WinUploadArtifact["Upload Artifact: nupkg"]
        WinPublishNuGet["Publish to nuget.org"]
    end
    
    subgraph UbuntuJob["build-ubuntu Job"]
        UbuntuCheckout["Checkout Code"]
        UbuntuSetupDotnet["Setup .NET 6.0.100"]
        UbuntuRunBuild["Execute build.ps1"]
    end
    
    PushMaster --> WindowsJob
    PushMaster --> UbuntuJob
    PullRequest --> WindowsJob
    PullRequest --> UbuntuJob
    Release --> WindowsJob
    Release --> UbuntuJob
    
    WinCheckout --> WinSetupDotnet
    WinSetupDotnet --> WinLocateMSBuild
    WinLocateMSBuild --> WinRunBuild
    WinRunBuild --> WinCopyArtifacts
    WinCopyArtifacts --> WinUploadArtifact
    WinUploadArtifact --> WinPublishNuGet
    
    UbuntuCheckout --> UbuntuSetupDotnet
    UbuntuSetupDotnet --> UbuntuRunBuild
    
    WinPublishNuGet -.only on tags.-> NuGetOrg["nuget.org"]
```

**Diagram: Complete CI/CD Workflow Execution**

**Sources:** [.github/workflows/build.yml:24-79]()

---

## Windows Build Job

### Job Configuration

The Windows job runs on `windows-latest` and performs the complete build, packaging, and publishing workflow.

**Key Steps:**

1. **Checkout** - Uses `actions/checkout@v3` to clone the repository
2. **Setup .NET** - Installs .NET SDK 6.0.100 via `actions/setup-dotnet@v3`
3. **Locate MSBuild** - Uses `vswhere.exe` to find the latest MSBuild installation
4. **Build** - Executes `build.ps1` with MSBuild in the PATH
5. **Collect Artifacts** - Copies `*.nupkg` and `*.snupkg` files to `nuget_files` directory
6. **Upload Artifacts** - Uploads NuGet packages as GitHub Actions artifacts (only on `master` or tags)
7. **Publish to NuGet** - Pushes packages to nuget.org using API key (only on tagged releases)

**Sources:** [.github/workflows/build.yml:25-63]()

### MSBuild Location Strategy

The workflow uses `vswhere.exe` to locate MSBuild dynamically:

```powershell
$msbuildPath = Split-Path (& "${env:ProgramFiles(x86)}\Microsoft Visual Studio\Installer\vswhere.exe" 
    -latest 
    -requires Microsoft.Component.MSBuild 
    -find MSBuild\Current\Bin\amd64\MSBuild.exe 
    | Select-Object -First 1) -Parent
$env:PATH = $msbuildPath + ';' + $env:PATH
```

This approach ensures the build uses the most recent MSBuild installation, which is required for building .NET Framework 3.5 targets that the .NET CLI cannot handle.

**Sources:** [.github/workflows/build.yml:38-41]()

### Artifact Collection

The workflow creates a `nuget_files` directory and copies all NuGet packages:

- **Condition:** Only runs on `master` branch pushes or tag pushes
- **Files Collected:** `*.nupkg` (main package) and `*.snupkg` (symbol package)
- **Source Location:** `src/bin/Release/`

**Sources:** [.github/workflows/build.yml:43-55]()

### NuGet Publishing

Publishing to nuget.org occurs only when a tag is pushed (indicating a release):

```powershell
Get-ChildItem src\bin\Release\dnlib.*.nupkg | ForEach-Object { 
    .\nuget.exe push $_.FullName 
        -ApiKey ${{secrets.NUGET_APIKEY}} 
        -NonInteractive 
        -Source https://api.nuget.org/v3/index.json 
}
```

The workflow:
1. Downloads the latest `nuget.exe` from nuget.org
2. Iterates over all `dnlib.*.nupkg` files in the Release output
3. Pushes each package using the `NUGET_APIKEY` secret
4. Uses non-interactive mode for automation

**Sources:** [.github/workflows/build.yml:57-62]()

---

## Ubuntu Build Job

### Job Configuration

The Ubuntu job runs on `ubuntu-latest` and serves as a cross-platform validation build. It does not generate artifacts or publish packages.

**Purpose:** Ensure dnlib builds correctly on Linux, which is important for developers using Linux or macOS environments.

**Key Steps:**

1. **Checkout** - Uses `actions/checkout@v3`
2. **Setup .NET** - Installs .NET SDK 6.0.100
3. **Build** - Executes `build.ps1` using PowerShell Core

**Limitations:** The Ubuntu job cannot build .NET Framework 3.5 targets because:
- MSBuild is not available on Linux
- .NET Framework reference assemblies for 3.5 are not available on NuGet
- The `build.ps1` script automatically excludes net35 when not running on Windows

**Sources:** [.github/workflows/build.yml:65-78]()

---

## Build Script (build.ps1)

### Overview

The `build.ps1` script provides a unified interface for building dnlib across different platforms and tools. It automatically selects between MSBuild and the .NET CLI based on the environment.

```mermaid
flowchart TD
    Start["build.ps1 Invoked"]
    
    CheckPlatform{"Platform is Windows<br/>AND -NoMsbuild not set?"}
    SetMsbuild["useMsbuild = true"]
    SetDotnet["useMsbuild = false<br/>NoTargetFrameworkNet35 = true"]
    
    UseMsbuild{"Use MSBuild?"}
    
    MsbuildRestore["msbuild -restore -t:Build"]
    MsbuildPack["msbuild -t:Pack src/dnlib.csproj"]
    
    DotnetBuild["dotnet build"]
    DotnetPack["dotnet pack src/dnlib.csproj"]
    
    Success["Build Complete"]
    
    Start --> CheckPlatform
    CheckPlatform -->|Yes| SetMsbuild
    CheckPlatform -->|No| SetDotnet
    
    SetMsbuild --> UseMsbuild
    SetDotnet --> UseMsbuild
    
    UseMsbuild -->|Yes| MsbuildRestore
    MsbuildRestore --> MsbuildPack
    MsbuildPack --> Success
    
    UseMsbuild -->|No| DotnetBuild
    DotnetBuild --> DotnetPack
    DotnetPack --> Success
```

**Diagram: Build Script Decision Flow**

**Sources:** [build.ps1:1-37]()

### Platform Detection

The script uses PowerShell's `$IsWindows` automatic variable to detect the platform:

| Variable | Value | Build Tool | net35 Support |
|----------|-------|------------|---------------|
| `$IsWindows` | `$true` or `$null` | MSBuild | Yes |
| `$IsWindows` | `$false` | dotnet CLI | No |
| `-NoMsbuild` flag | Set | dotnet CLI | No |

When MSBuild is not used, the script sets `$env:NoTargetFrameworkNet35 = 'true'`, which the project file reads to exclude the net35 target framework.

**Sources:** [build.ps1:13-21]()

### MSBuild Path

The build script expects MSBuild to be available in the PATH when running on Windows. The GitHub Actions workflow adds it explicitly using `vswhere.exe`.

**MSBuild Commands:**

1. **Build:** `msbuild -v:m -restore -t:Build -p:Configuration=Release`
   - `-v:m` - Minimal verbosity
   - `-restore` - Restore NuGet packages
   - `-t:Build` - Build target
   - `-p:Configuration=Release` - Release configuration

2. **Pack:** `msbuild -v:m -t:Pack -p:Configuration=Release src/dnlib.csproj`
   - `-t:Pack` - Create NuGet package
   - Only packs the main dnlib project, not Examples

**Sources:** [build.ps1:23-27]()

### .NET CLI Path

When MSBuild is not available, the script falls back to .NET CLI:

1. **Build:** `dotnet build -v:m -c Release`
2. **Pack:** `dotnet pack -v:m -c Release src/dnlib.csproj`

**Note:** The .NET CLI cannot target .NET Framework 3.5 due to [MSBuild issue #1333](https://github.com/Microsoft/msbuild/issues/1333), which is why the project file conditionally excludes it.

**Sources:** [build.ps1:29-34]()

---

## Project Configuration for CI

### CI-Specific Properties

The project file contains special configuration that activates during CI builds:

```xml
<PropertyGroup Condition="'$(GITHUB_ACTIONS)' == 'true'">
  <ContinuousIntegrationBuild>true</ContinuousIntegrationBuild>
</PropertyGroup>
```

When `GITHUB_ACTIONS` environment variable is set, the build enables:
- **Deterministic builds** - Ensures reproducible compilation
- **Source Link** - Embeds source repository information for debugging
- **Portable PDB** - Generates debugging symbols that work across platforms

**Sources:** [src/dnlib.csproj:52-54]()

### Target Frameworks

The project defines multiple target frameworks to ensure broad compatibility:

```xml
<TargetFrameworks>netstandard2.0;net45;net6.0</TargetFrameworks>
<TargetFrameworks Condition=" '$(NoTargetFrameworkNet35)' != 'true' ">
  $(TargetFrameworks);net35
</TargetFrameworks>
```

| Framework | Compatibility | Build Requirement |
|-----------|--------------|-------------------|
| `net35` | .NET Framework 3.5+ | MSBuild only |
| `net45` | .NET Framework 4.5+ | MSBuild or .NET CLI |
| `netstandard2.0` | .NET Standard 2.0 | MSBuild or .NET CLI |
| `net6.0` | .NET 6+ | MSBuild or .NET CLI |

**Sources:** [src/dnlib.csproj:8-12]()

### Package Generation

The project is configured to generate NuGet packages with complete metadata:

- **Package ID:** `dnlib`
- **Version:** Defined in `<Version>` element (currently 4.5.0)
- **Symbol Package:** `.snupkg` format for debugging support
- **Source Link:** Enabled via `Microsoft.SourceLink.GitHub` package
- **Deterministic:** Ensures byte-for-byte reproducible builds
- **Strong Naming:** Signed with `dnlib.snk` key file

**Sources:** [src/dnlib.csproj:20-46]()

---

## NuGet Package Structure

### Generated Artifacts

Each successful build on Windows produces the following artifacts:

1. **dnlib.{version}.nupkg**
   - Main NuGet package containing compiled assemblies for all target frameworks
   - Includes `LICENSE.txt` and `README.md`
   - Strong-name signed

2. **dnlib.{version}.snupkg**
   - Symbol package containing PDB files
   - Enables source debugging via Source Link
   - Uploaded to nuget.org symbol server

**Sources:** [src/dnlib.csproj:34-35](), [.github/workflows/build.yml:48]()

### Package Dependencies

The NuGet package includes conditional dependencies:

| Target Framework | Dependencies |
|-----------------|--------------|
| `netstandard2.0` | `System.Reflection.Emit` 4.7.0<br/>`System.Reflection.Emit.Lightweight` 4.7.0 |
| `net35`, `net45`, `net6.0` | None (framework-provided) |

**Sources:** [src/dnlib.csproj:66-69]()

---

## Build Matrix Summary

```mermaid
graph TB
    subgraph "Trigger Conditions"
        T1["Push to master"]
        T2["Pull Request"]
        T3["Tagged Release"]
    end
    
    subgraph "Windows Build"
        W1["Build: net35, net45, netstandard2.0, net6.0"]
        W2["Pack: dnlib.nupkg + dnlib.snupkg"]
        W3["Upload: Artifacts"]
        W4["Publish: nuget.org"]
    end
    
    subgraph "Ubuntu Build"
        U1["Build: net45, netstandard2.0, net6.0"]
        U2["Validate: Cross-platform compatibility"]
    end
    
    T1 --> W1
    T1 --> U1
    T2 --> W1
    T2 --> U1
    T3 --> W1
    T3 --> U1
    
    W1 --> W2
    W2 --> W3
    W3 -.master or tag.-> W4
    W4 -.tag only.-> NuGet["nuget.org"]
    
    U1 --> U2
```

**Diagram: Build Matrix and Artifact Flow**

**Sources:** [.github/workflows/build.yml:1-79]()

---

## Conditional Execution

The workflow uses GitHub Actions conditional syntax to control when steps execute:

### Artifact Upload Conditions

```yaml
if: github.ref == 'refs/heads/master' || startsWith(github.ref, 'refs/tags/')
```

This condition ensures artifacts are only uploaded when:
- Code is pushed to the `master` branch, OR
- A tag is pushed (release scenario)

Pull request builds do not upload artifacts to conserve storage.

**Sources:** [.github/workflows/build.yml:44](), [.github/workflows/build.yml:51]()

### NuGet Publishing Condition

```yaml
if: startsWith(github.ref, 'refs/tags/')
```

Publishing to nuget.org only occurs when a tag is pushed, ensuring that:
- Development builds on `master` are not published
- Only intentional releases (created by tagging) reach nuget.org
- The version in the tag should match the version in `dnlib.csproj`

**Sources:** [.github/workflows/build.yml:58]()

---

## Secrets and Security

The workflow requires the following GitHub secret:

| Secret Name | Purpose | Usage |
|------------|---------|-------|
| `NUGET_APIKEY` | NuGet.org API key | Authenticates package publishing |

This secret must be configured in the repository settings under **Settings → Secrets and variables → Actions**.

**Sources:** [.github/workflows/build.yml:62]()

---

## Error Handling

### Exit Code Propagation

The `build.ps1` script checks for build failures and propagates exit codes:

```powershell
msbuild -v:m -restore -t:Build -p:Configuration=$configuration
if ($LASTEXITCODE) { exit $LASTEXITCODE }
```

This ensures that if any build command fails, the entire script exits with a non-zero code, causing the GitHub Actions workflow to fail and notify developers.

**Sources:** [build.ps1:24-27](), [build.ps1:30-33]()

### Artifact Upload Failures

The artifact upload step is configured with `if-no-files-found: error`, ensuring the workflow fails if the expected NuGet packages are not generated:

```yaml
if-no-files-found: error
```

**Sources:** [.github/workflows/build.yml:55]()

---

## Release Workflow

The complete release process follows this sequence:

1. **Developer creates a Git tag** (e.g., `v4.5.0`)
2. **Push tag to GitHub:** `git push origin v4.5.0`
3. **GitHub Actions triggered** by tag push
4. **Windows job executes:**
   - Builds all target frameworks with MSBuild
   - Generates NuGet packages
   - Uploads packages as GitHub Actions artifacts
   - Publishes packages to nuget.org
5. **Ubuntu job executes:**
   - Validates Linux compatibility
6. **Packages appear on nuget.org** within minutes

**Note:** The version in the tag should match `<Version>` in `dnlib.csproj:22`().

**Sources:** [.github/workflows/build.yml:18-19](), [.github/workflows/build.yml:57-62]()

---

## Integration with Source Control

### Source Link Configuration

The project includes `Microsoft.SourceLink.GitHub` to embed source repository URLs in PDB files:

```xml
<PublishRepositoryUrl>true</PublishRepositoryUrl>
<EmbedUntrackedSources>true</EmbedUntrackedSources>
```

This enables:
- **Step-through debugging** of dnlib source code from NuGet packages
- **Symbol server integration** with Visual Studio and other debuggers
- **Source file retrieval** directly from GitHub during debugging sessions

**Sources:** [src/dnlib.csproj:32-33](), [src/dnlib.csproj:63]()

---

## Summary

The dnlib CI/CD pipeline is designed for:

- **Cross-platform validation** - Ensures Linux compatibility
- **Automated releases** - Tag-based publishing to nuget.org
- **Complete framework coverage** - Builds net35, net45, netstandard2.0, and net6.0
- **Debugging support** - Generates symbol packages with Source Link
- **Reproducible builds** - Deterministic compilation for security and verification

The workflow balances the constraint that .NET Framework 3.5 requires Windows/MSBuild while ensuring the library remains buildable on Linux for modern target frameworks.

**Sources:** [.github/workflows/build.yml:1-79](), [build.ps1:1-37](), [src/dnlib.csproj:1-71]()