<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 1 Overview · fetched 2026-11-16 -->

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

