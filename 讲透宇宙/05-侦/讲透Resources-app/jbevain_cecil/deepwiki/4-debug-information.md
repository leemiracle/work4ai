<!-- source: DeepWiki mcp.deepwiki.com · repo jbevain/cecil · page 4 Debug Information · fetched 2026-11-16 -->

# Debug Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.Cil/Symbols.cs](Mono.Cecil.Cil/Symbols.cs)
- [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs](symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs)
- [symbols/pdb/Mono.Cecil.Pdb/NativePdbWriter.cs](symbols/pdb/Mono.Cecil.Pdb/NativePdbWriter.cs)
- [symbols/pdb/Test/Mono.Cecil.Tests/PdbTests.cs](symbols/pdb/Test/Mono.Cecil.Tests/PdbTests.cs)

</details>



This page covers Mono.Cecil's debug symbol system, which provides support for reading and writing debugging information from .NET assemblies. The debug information system enables access to source code mapping, local variable names, method scopes, and other debugging metadata stored in various symbol formats.

For information about manipulating CIL instructions and method bodies, see [CIL Instructions](#3.1). For details about the PE file format's debug directory, see [PE File Format](#2.3).

## Debug Symbol Architecture

Mono.Cecil's debug information system is built on a layered architecture that abstracts different symbol formats behind common interfaces. The system automatically detects and loads the appropriate symbol format, then provides a unified API for accessing debug information.

```mermaid
graph TD
    subgraph "Symbol Format Detection"
        DefaultProvider["DefaultSymbolReaderProvider"]
        EmbeddedCheck["Check Embedded PDB"]
        FormatDetection["Detect Symbol Format"]
        FileCheck["Check Symbol Files"]
    end
    
    subgraph "Symbol Readers"
        PdbReader["NativePdbReader"]
        PortableReader["PortablePdbReader"] 
        MdbReader["MdbReader"]
        EmbeddedReader["EmbeddedPortablePdbReader"]
    end
    
    subgraph "Debug Information Model"
        MethodDebugInfo["MethodDebugInformation"]
        ScopeInfo["ScopeDebugInformation"]
        SequencePoints["SequencePoint Collection"]
        VariableInfo["VariableDebugInformation"]
        DocumentInfo["Document"]
    end
    
    DefaultProvider --> EmbeddedCheck
    EmbeddedCheck --> FormatDetection
    FormatDetection --> FileCheck
    
    FileCheck --> PdbReader
    FileCheck --> PortableReader
    FileCheck --> MdbReader
    EmbeddedCheck --> EmbeddedReader
    
    PdbReader --> MethodDebugInfo
    PortableReader --> MethodDebugInfo
    MdbReader --> MethodDebugInfo
    EmbeddedReader --> MethodDebugInfo
    
    MethodDebugInfo --> ScopeInfo
    MethodDebugInfo --> SequencePoints
    ScopeInfo --> VariableInfo
    SequencePoints --> DocumentInfo
```

Sources: [Mono.Cecil.Cil/Symbols.cs:903-955](), [Mono.Cecil.Cil/Symbols.cs:1025-1112]()

## Symbol Format Support

The debug information system supports multiple symbol formats through a provider pattern. Each format has dedicated reader and writer implementations that implement common interfaces.

| Format | Provider Class | File Extension | Description |
|--------|---------------|----------------|-------------|
| Native PDB | `NativePdbReaderProvider` | `.pdb` | Windows-specific PDB format |
| Portable PDB | `PortablePdbReaderProvider` | `.pdb` | Cross-platform PDB format |
| Embedded Portable PDB | `EmbeddedPortablePdbReaderProvider` | N/A | PDB embedded in PE file |
| Mono MDB | `MdbReaderProvider` | `.mdb` | Mono debugger format |

### Symbol Format Auto-Detection

The `DefaultSymbolReaderProvider` implements automatic format detection using the following priority order:

```mermaid
flowchart TD
    Start["Assembly Module"] --> CheckEmbedded["Check module.HasDebugHeader"]
    CheckEmbedded -->|"Yes"| EmbeddedPdb["Use EmbeddedPortablePdbReader"]
    CheckEmbedded -->|"No"| CheckPdb["Check for .pdb file"]
    
    CheckPdb -->|"Exists"| DetectPdbType["Detect PDB type"]
    DetectPdbType --> IsPortable{"IsPortablePdb()?"}
    IsPortable -->|"Yes"| PortablePdb["Use PortablePdbReader"]
    IsPortable -->|"No"| NativePdb["Use NativePdbReader"]
    
    CheckPdb -->|"Not found"| CheckMdb["Check for .mdb file"]
    CheckMdb -->|"Exists"| MonoMdb["Use MdbReader"]
    CheckMdb -->|"Not found"| NoSymbols["No symbols found"]
```

Sources: [Mono.Cecil.Cil/Symbols.cs:917-955](), [Mono.Cecil.Cil/Symbols.cs:1210-1228]()

## Debug Information Object Model

The debug information is represented through a hierarchical object model that mirrors the structure of debugging data in symbol files.

```mermaid
classDiagram
    class MethodDebugInformation {
        +MethodDefinition Method
        +Collection~SequencePoint~ SequencePoints
        +ScopeDebugInformation Scope
        +MethodDefinition StateMachineKickOffMethod
        +GetSequencePoint(Instruction) SequencePoint
        +GetSequencePointMapping() Dictionary
        +TryGetName(VariableDefinition, out string) bool
    }
    
    class ScopeDebugInformation {
        +InstructionOffset Start
        +InstructionOffset End
        +ImportDebugInformation Import
        +Collection~ScopeDebugInformation~ Scopes
        +Collection~VariableDebugInformation~ Variables
        +Collection~ConstantDebugInformation~ Constants
        +TryGetName(VariableDefinition, out string) bool
    }
    
    class SequencePoint {
        +int Offset
        +Document Document
        +int StartLine
        +int StartColumn
        +int EndLine
        +int EndColumn
        +bool IsHidden
    }
    
    class VariableDebugInformation {
        +int Index
        +string Name
        +VariableAttributes Attributes
        +bool IsDebuggerHidden
    }
    
    class Document {
        +string Url
        +Guid LanguageGuid
        +Guid LanguageVendorGuid
        +Guid TypeGuid
        +Guid HashAlgorithmGuid
        +byte[] Hash
    }
    
    class ImportDebugInformation {
        +ImportDebugInformation Parent
        +Collection~ImportTarget~ Targets
    }
    
    MethodDebugInformation *-- "0..*" SequencePoint
    MethodDebugInformation *-- "0..1" ScopeDebugInformation
    ScopeDebugInformation *-- "0..*" ScopeDebugInformation
    ScopeDebugInformation *-- "0..*" VariableDebugInformation
    ScopeDebugInformation *-- "0..1" ImportDebugInformation
    SequencePoint --> Document
```

Sources: [Mono.Cecil.Cil/Symbols.cs:721-850](), [Mono.Cecil.Cil/Symbols.cs:94-189](), [Mono.Cecil.Cil/Symbols.cs:300-345]()

## Symbol Provider Implementation

Each symbol format implements the `ISymbolReader` and `ISymbolWriter` interfaces, providing format-specific logic for reading and writing debug information.

### Native PDB Implementation

The Native PDB implementation uses the Microsoft CCI PDB library to read Windows PDB files:

```mermaid
graph TD
    subgraph "Native PDB Reader Flow"
        PdbFile["PdbFile.LoadFunctions()"]
        ProcessHeader["ProcessDebugHeader()"]
        ValidateGuid["Validate GUID match"]
        LoadFunctions["Load PdbFunction data"]
        
        ReadMethod["Read(MethodDefinition)"]
        ReadSequencePoints["ReadSequencePoints()"]
        ReadScopes["ReadScopeAndLocals()"]
        ReadImports["GetImport()"]
        BuildMethodInfo["Build MethodDebugInformation"]
    end
    
    PdbFile --> ProcessHeader
    ProcessHeader --> ValidateGuid
    ValidateGuid --> LoadFunctions
    
    ReadMethod --> ReadSequencePoints
    ReadMethod --> ReadScopes
    ReadMethod --> ReadImports
    ReadSequencePoints --> BuildMethodInfo
    ReadScopes --> BuildMethodInfo
    ReadImports --> BuildMethodInfo
```

### Key Components

**ImageDebugHeader**: Contains PE debug directory entries that specify where debug information is located.

**SymbolProvider**: Factory class that dynamically loads symbol format implementations based on the requested format.

**InstructionOffset**: Represents instruction positions that can reference either concrete `Instruction` objects or raw offsets.

Sources: [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:47-67](), [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:98-150](), [Mono.Cecil.Cil/Symbols.cs:1032-1112]()

## Custom Debug Information

The system supports extensible custom debug information through the `CustomDebugInformation` base class. Standard custom debug information types include:

| Type | Class | Purpose |
|------|-------|---------|
| State Machine Scope | `StateMachineScopeDebugInformation` | Iterator/async method scopes |
| Async Method Body | `AsyncMethodBodyDebugInformation` | Async yield/resume points |
| Embedded Source | `EmbeddedSourceDebugInformation` | Source code embedded in PDB |
| Source Link | `SourceLinkDebugInformation` | Source control mapping |
| Dynamic Variable | `DynamicVariableDebugInformation` | Dynamic type information |

### Async Debug Information Example

The async debug information tracks yield points, resume points, and resume methods for async state machines:

```mermaid
graph LR
    subgraph "Async Method Debug Info"
        AsyncBody["AsyncMethodBodyDebugInformation"]
        CatchHandler["CatchHandler: InstructionOffset"]
        Yields["Yields: Collection&lt;InstructionOffset&gt;"]
        Resumes["Resumes: Collection&lt;InstructionOffset&gt;"]
        ResumeMethods["ResumeMethods: Collection&lt;MethodDefinition&gt;"]
    end
    
    AsyncBody --> CatchHandler
    AsyncBody --> Yields
    AsyncBody --> Resumes
    AsyncBody --> ResumeMethods
```

Sources: [Mono.Cecil.Cil/Symbols.cs:514-571](), [Mono.Cecil.Cil/Symbols.cs:601-619](), [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:125-147]()

## Working with Symbol Readers

### Reading Debug Information

To read debug information, use a symbol reader provider appropriate for your symbol format:

```csharp
var readerParameters = new ReaderParameters {
    SymbolReaderProvider = new DefaultSymbolReaderProvider()
};
var module = ModuleDefinition.ReadModule("assembly.dll", readerParameters);

// Access debug information
var method = module.GetType("MyClass").GetMethod("MyMethod");
var debugInfo = method.DebugInformation;
```

### Symbol Reader Interface

The `ISymbolReader` interface provides the core functionality for reading debug information:

- `ProcessDebugHeader(ImageDebugHeader)`: Validates and processes PE debug headers
- `Read(MethodDefinition)`: Reads debug information for a specific method
- `Read(ICustomDebugInformationProvider)`: Reads custom debug information

### Symbol Writer Interface

The `ISymbolWriter` interface enables writing debug information to symbol files:

- `Write(MethodDebugInformation)`: Writes debug information for a method
- `GetDebugHeader()`: Returns PE debug header entries
- `Write()`: Finalizes the symbol file

Sources: [Mono.Cecil.Cil/Symbols.cs:852-858](), [Mono.Cecil.Cil/Symbols.cs:1114-1127](), [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:35-38]()

---

