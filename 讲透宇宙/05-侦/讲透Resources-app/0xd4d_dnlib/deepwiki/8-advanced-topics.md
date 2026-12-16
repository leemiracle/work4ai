<!-- source: DeepWiki mcp.deepwiki.com · repo 0xd4d/dnlib · page 8 Advanced Topics · fetched 2026-11-16 -->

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

