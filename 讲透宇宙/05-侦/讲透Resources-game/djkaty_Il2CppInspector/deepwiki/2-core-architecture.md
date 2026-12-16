<!-- source: DeepWiki mcp.deepwiki.com · repo djkaty/Il2CppInspector · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs](Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs)
- [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs](Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs)
- [Il2CppInspector.Common/IL2CPP/ImageScan.cs](Il2CppInspector.Common/IL2CPP/ImageScan.cs)
- [Il2CppInspector.Common/IL2CPP/Metadata.cs](Il2CppInspector.Common/IL2CPP/Metadata.cs)
- [Il2CppInspector.Common/Model/AppMethod.cs](Il2CppInspector.Common/Model/AppMethod.cs)
- [Il2CppInspector.Common/Model/AppModel.cs](Il2CppInspector.Common/Model/AppModel.cs)
- [Il2CppInspector.Common/Model/AppType.cs](Il2CppInspector.Common/Model/AppType.cs)
- [Il2CppInspector.Common/MultiKeyDictionary.cs](Il2CppInspector.Common/MultiKeyDictionary.cs)
- [Il2CppTests/TestRunner.cs](Il2CppTests/TestRunner.cs)
- [Il2CppTests/TestRunnerConfig.cs](Il2CppTests/TestRunnerConfig.cs)
- [README.md](README.md)

</details>



This page describes the central architecture of Il2CppInspector, explaining the major components, data flow, and the relationships between core system elements. For binary and metadata analysis specifics, see [Binary and Metadata Analysis](#2.1). For information about file format readers, see [File Format Readers](#2.2). For details on the plugin system, see [Plugin System](#2.3).

## Overview

Il2CppInspector processes IL2CPP (Intermediate Language to C++) binaries through a pipeline architecture. The system first processes input files (binaries and metadata), analyzes their structure, creates type models representing the original .NET types, and finally generates various outputs such as C# stubs, C++ scaffolding, or Python scripts for disassemblers.

## Core Components

### Main Component Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Inspector["Il2CppInspector"]
        Binary["Il2CppBinary"]
        Meta["Metadata"]
        TypeMod["TypeModel"]
        AppMod["AppModel"]
    end
    
    subgraph "Input"
        IL2CPPBin["IL2CPP Binary"]
        MetadataFile["global-metadata.dat"]
        Package["APK/AAB/IPA/XAPK"]
    end
    
    subgraph "Outputs"
        CS["C# Code Stubs"]
        DLL[".NET Assembly Shims"]
        CPP["C++ Scaffolding"]
        PY["Python Scripts"]
        JSON["JSON Metadata"]
    end
    
    Package --> IL2CPPBin & MetadataFile
    IL2CPPBin --> Binary
    MetadataFile --> Meta
    
    Binary & Meta --> Inspector
    Inspector --> TypeMod
    TypeMod --> AppMod
    
    TypeMod --> CS & DLL
    AppMod --> CPP & PY & JSON
    
    Inspector -.-> PluginPoints[Plugin Integration Points]
    Binary -.-> PluginPoints
    Meta -.-> PluginPoints
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:18-30](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:18-37](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:17-24](), [Il2CppInspector.Common/Model/AppModel.cs:21-24]()

### Key Components and Their Responsibilities

1. **Il2CppInspector**: The central coordination class that ties together binary and metadata into a cohesive API.
2. **Il2CppBinary**: Responsible for analyzing the IL2CPP binary file and extracting its structures.
3. **Metadata**: Processes the global-metadata.dat file and extracts type definitions, methods, and other metadata.
4. **TypeModel**: Represents the .NET type system reconstructed from the binary and metadata.
5. **AppModel**: Represents the entire application structure as C++ types and code.

## Data Flow and Processing Pipeline

The core pipeline of Il2CppInspector follows these main processing steps:

```mermaid
flowchart LR
    subgraph "Input Phase"
        IL2CPP["IL2CPP Binary"]
        META["IL2CPP Metadata"]
        PKG["Package Files"]
    end
    
    subgraph "Processing Phase"
        PKG --> Unpacking["Package Extraction"]
        Unpacking --> IL2CPP & META
        
        IL2CPP --> BinAnalysis["Binary Analysis"]
        META --> MetaAnalysis["Metadata Analysis"]
        
        BinAnalysis --> Structures["Binary Structures"]
        MetaAnalysis --> Types["Type Definitions"]
        
        Structures & Types --> TypeModeling["Type Model Creation"]
        TypeModeling --> AppModeling["App Model Creation"]
    end
    
    subgraph "Output Phase"
        TypeModeling --> CSGen["C# Generation"]
        TypeModeling --> DLLGen["DLL Generation"]
        AppModeling --> CPPGen["C++ Generation"]
        AppModeling --> PyGen["Python Generation"]
        AppModeling --> JSONGen["JSON Generation"]
    end
    
    CSGen --> CS["C# Code Stubs"]
    DLLGen --> DLL[".NET Assembly Shims"]
    CPPGen --> CPP["C++ Scaffolding"]
    PyGen --> PY["Python Scripts"]
    JSONGen --> JSON["JSON Metadata"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332](), [Il2CppTests/TestRunner.cs:104-134]()

## Key Classes and Relationships

```mermaid
classDiagram
    class Il2CppInspector {
        +Il2CppBinary Binary
        +Metadata Metadata
        +Dictionary FunctionAddresses
        +List MetadataUsages
        +GetMethodPointer()
        +GetGenericMethodPointer()
        +GetInvokerIndex()
        +GetVTable()
        +LoadFromFile()
        +LoadFromPackage()
    }
    
    class Il2CppBinary {
        +IFileFormatStream Image
        +Metadata Metadata
        +Dictionary APIExports
        +Il2CppCodeRegistration CodeRegistration
        +Il2CppMetadataRegistration MetadataRegistration
        +List TypeReferences
        +Dictionary Modules
        +Load()
        +FindRegistrationStructs()
        +SaveToFile()
    }
    
    class Metadata {
        +Il2CppGlobalMetadataHeader Header
        +Il2CppAssemblyDefinition[] Assemblies
        +Il2CppImageDefinition[] Images
        +Il2CppTypeDefinition[] Types
        +Il2CppMethodDefinition[] Methods
        +Il2CppFieldDefinition[] Fields
        +Dictionary Strings
        +FromStream()
        +Initialize()
        +SaveToFile()
    }
    
    class TypeModel {
        +Il2CppInspector Package
        +List Assemblies
        +Dictionary TypesByDefinitionIndex
        +Dictionary TypesByReferenceIndex
        +List MethodsByDefinitionIndex
        +GetType()
        +GetMetadataUsageType()
        +GetMetadataUsageMethod()
    }
    
    class AppModel {
        +CppTypeCollection CppTypeCollection
        +List DependencyOrderedCppTypes
        +MultiKeyDictionary Methods
        +MultiKeyDictionary Types
        +Dictionary Strings
        +TypeModel TypeModel
        +List Exports
        +Build()
        +GetAddressMap()
    }
    
    Il2CppInspector --> Il2CppBinary : Contains
    Il2CppInspector --> Metadata : Contains
    Il2CppBinary --> Metadata : References
    TypeModel --> Il2CppInspector : References as Package
    AppModel --> TypeModel : Contains
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:18-67](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:18-87](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:17-53](), [Il2CppInspector.Common/Model/AppModel.cs:21-69]()

## Loading and Processing Sequence

The following diagram illustrates the sequence of operations when loading and processing an IL2CPP application:

```mermaid
sequenceDiagram
    participant Client
    participant Il2CppInspector
    participant Metadata
    participant Il2CppBinary
    participant TypeModel
    participant AppModel
    participant OutputGenerator
    
    Client->>Il2CppInspector: LoadFromFile/LoadFromPackage
    Il2CppInspector->>Metadata: FromStream(metadataStream)
    Metadata-->>Il2CppInspector: metadata
    
    Il2CppInspector->>Il2CppBinary: Load(stream, metadata)
    Il2CppBinary->>Il2CppBinary: FindRegistrationStructs
    Il2CppBinary->>Il2CppBinary: PrepareMetadata
    Il2CppBinary-->>Il2CppInspector: binary
    
    Il2CppInspector->>Il2CppInspector: new Il2CppInspector(binary, metadata)
    Il2CppInspector->>Il2CppInspector: Process field/parameter default values
    Il2CppInspector->>Il2CppInspector: Build metadata usages
    Il2CppInspector-->>Client: inspectors
    
    Client->>TypeModel: new TypeModel(inspector)
    TypeModel->>TypeModel: Build type model
    TypeModel-->>Client: typeModel
    
    Client->>AppModel: new AppModel(typeModel)
    AppModel->>AppModel: Build()
    AppModel-->>Client: appModel
    
    Client->>OutputGenerator: Generate(typeModel/appModel)
    OutputGenerator-->>Client: output files
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:136-157](), [Il2CppTests/TestRunner.cs:103-195]()

## Data Structures

The core architecture processes several key data structures that represent different aspects of an IL2CPP application:

### Binary Structures

* **Il2CppCodeRegistration**: Contains pointers to method implementations, invokers, and generic method tables
* **Il2CppMetadataRegistration**: Contains pointers to type references, field offsets, and other metadata
* **Il2CppCodeGenModule**: Represents a module in the IL2CPP binary with method pointers and invoker indices

### Metadata Structures

* **Il2CppGlobalMetadataHeader**: Header containing offsets to various metadata sections
* **Il2CppTypeDefinition**: Represents a .NET type definition
* **Il2CppMethodDefinition**: Represents a .NET method definition
* **Il2CppFieldDefinition**: Represents a .NET field definition
* **Il2CppPropertyDefinition**: Represents a .NET property definition
* **Il2CppEventDefinition**: Represents a .NET event definition

### Model Structures

* **TypeInfo**: Reflection representation of a .NET type
* **MethodInfo**: Reflection representation of a .NET method
* **AppType**: Combined IL2CPP/C++ representation of a type
* **AppMethod**: Combined IL2CPP/C++ representation of a method
* **CppType**: C++ representation of a type

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:35-62](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:30-91](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:19-45](), [Il2CppInspector.Common/Model/AppType.cs:13-49](), [Il2CppInspector.Common/Model/AppMethod.cs:13-43]()

## Binary Analysis Process

The following diagram illustrates how Il2CppInspector analyzes an IL2CPP binary:

```mermaid
flowchart TD
    Start["Load Binary"] --> DetectFormat["Detect File Format"]
    
    DetectFormat --> LoadBinary["Load Binary Image"]
    LoadBinary --> FindRegistration["Find Registration Structures"]
    
    FindRegistration --> Symbols["Try Symbol Table Lookup"]
    Symbols --> |"Found"| UseSymbols["Use Symbol Table"]
    Symbols --> |"Not Found"| CodeAnalysis["Try Code Analysis"]
    
    CodeAnalysis --> |"Found"| UseCode["Use Code Heuristics"]
    CodeAnalysis --> |"Not Found"| DataAnalysis["Try Data Heuristics"]
    
    DataAnalysis --> |"Found"| UseData["Use Data Heuristics"]
    DataAnalysis --> |"Not Found"| Fail["Analysis Failed"]
    
    UseSymbols & UseCode & UseData --> PrepMeta["Prepare Metadata"]
    
    PrepMeta --> ReadCode["Read CodeRegistration"]
    PrepMeta --> ReadMeta["Read MetadataRegistration"]
    
    ReadCode & ReadMeta --> ExtractData["Extract Binary Data"]
    
    ExtractData --> ProcessBinary["Process Binary Complete"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:136-407](), [Il2CppInspector.Common/IL2CPP/ImageScan.cs:16-219]()

## Metadata Processing

The metadata processing flow includes:

```mermaid
flowchart TD
    Start["Load Metadata"] --> ReadHeader["Read Metadata Header"]
    ReadHeader --> ValidateHeader["Validate Header"]
    ValidateHeader --> DetectVersion["Detect Metadata Version"]
    
    DetectVersion --> ReadMetadataArrays["Read Metadata Arrays"]
    ReadMetadataArrays --> ReadStrings["Read String Table"]
    ReadStrings --> ReadStringLiterals["Read String Literals"]
    
    ReadStringLiterals --> ProcessMetadata["Process Metadata Complete"]
    
    Plugin1["Plugin Pre-Process Hook"] -.-> ReadHeader
    ProcessMetadata -.-> Plugin2["Plugin Post-Process Hook"]
```

Sources: [Il2CppInspector.Common/IL2CPP/Metadata.cs:71-205]()

## Integration with Other Subsystems

The core architecture integrates with several other subsystems:

### File Format Readers

The binary analysis process uses various file format readers to handle different types of IL2CPP binaries:

* **PEReader**: For Windows DLLs and executables
* **ElfReader**: For Android and Linux shared objects
* **MachOReader**: For iOS and macOS applications
* **APKReader**: For Android application packages
* **AABReader**: For Android App Bundles

### Plugin System

The core architecture provides several integration points for plugins:

* **LoadPipelineStarting**: Called at the start of the loading process
* **PreProcessMetadata**: Called before processing metadata
* **PostProcessMetadata**: Called after processing metadata
* **PreProcessImage**: Called before processing the binary image
* **PostProcessImage**: Called after processing the binary image
* **PreProcessBinary**: Called before processing the binary data
* **PostProcessBinary**: Called after processing the binary data
* **PostProcessPackage**: Called after the entire package has been processed

### Output Generators

The core model feeds into various output generators:

* **CSharpCodeStubs**: Generates C# code stubs from the TypeModel
* **AssemblyShims**: Generates .NET assembly shims from the TypeModel
* **CppScaffolding**: Generates C++ scaffolding from the AppModel
* **PythonScript**: Generates Python scripts for disassemblers from the AppModel
* **JSONMetadata**: Generates JSON metadata from the AppModel

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:404-501](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:287-406](), [Il2CppInspector.Common/IL2CPP/Metadata.cs:74-204](), [Il2CppTests/TestRunner.cs:141-192]()

## Memory Management

The core architecture uses a mix of memory management strategies:

| Component | Memory Management | Notes |
|-----------|-------------------|-------|
| Il2CppInspector | References to pre-loaded structures | Central coordination point |
| Il2CppBinary | Stream-based reading with mapped objects | Minimizes memory usage for large binaries |
| Metadata | Complete in-memory model | Metadata is typically smaller than binaries |
| TypeModel | In-memory reflection model | Built on-demand from Il2CppInspector |
| AppModel | In-memory C++ type model | Built on-demand from TypeModel |

Sources: [Il2CppInspector.Common/IL2CPP/Il2CppInspector.cs:229-332](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:257-269](), [Il2CppInspector.Common/Model/AppModel.cs:104-117]()

## Version Handling

Il2CppInspector supports multiple versions of IL2CPP, from Unity 5.3.0 onwards. The core architecture includes version detection and adaptation:

* **Metadata Version Detection**: Automatically detects the metadata version from the header
* **Binary Version Detection**: May infer the binary version from metadata, or use provided Unity version
* **Version-Specific Structures**: Adjusts field layouts and processing based on detected version
* **Unity Version Targeting**: AppModel can target specific Unity versions for accurate C++ representation

Sources: [Il2CppInspector.Common/IL2CPP/Metadata.cs:96-119](), [Il2CppInspector.Common/IL2CPP/Il2CppBinary.cs:279-344](), [Il2CppInspector.Common/Model/AppModel.cs:142-148]()

## MultiKeyDictionary

The core architecture uses `MultiKeyDictionary<K, L, V>` to create bidirectional mappings between different representations of the same entity:

* **Types.Add(TypeInfo, CppComplexType, AppType)**: Maps .NET types to their C++ representation
* **Methods.Add(MethodBase, CppFnPtrType, AppMethod)**: Maps .NET methods to their C++ representation
* **AvailableAPIs.Add(string, ulong, CppFnPtrType)**: Maps API names to their addresses and types

This allows querying by either key type, facilitating cross-referencing between .NET and C++ entities.

Sources: [Il2CppInspector.Common/Model/AppModel.cs:43-47](), [Il2CppInspector.Common/Model/AppModel.cs:165-174](), [Il2CppInspector.Common/Model/AppModel.cs:187-198](), [Il2CppInspector.Common/MultiKeyDictionary.cs:24-326]()

## Summary

The core architecture of Il2CppInspector consists of a pipeline that processes IL2CPP binaries and metadata, reconstructs the original .NET type system, and provides various outputs for reverse engineering. The key components (Il2CppInspector, Il2CppBinary, Metadata, TypeModel, and AppModel) work together to provide a comprehensive analysis of IL2CPP applications.

---

