<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 2 Getting Started · fetched 2026-11-16 -->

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

