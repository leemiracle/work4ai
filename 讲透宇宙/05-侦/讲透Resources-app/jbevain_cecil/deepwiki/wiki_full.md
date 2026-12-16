# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.nuspec](Mono.Cecil.nuspec)
- [Mono.Cecil/AssemblyInfo.cs](Mono.Cecil/AssemblyInfo.cs)
- [ProjectInfo.cs](ProjectInfo.cs)
- [Test/Mono.Cecil.Tests/AssemblyInfo.cs](Test/Mono.Cecil.Tests/AssemblyInfo.cs)
- [rocks/Mono.Cecil.Rocks/AssemblyInfo.cs](rocks/Mono.Cecil.Rocks/AssemblyInfo.cs)
- [symbols/mdb/Mono.Cecil.Mdb/AssemblyInfo.cs](symbols/mdb/Mono.Cecil.Mdb/AssemblyInfo.cs)
- [symbols/pdb/Mono.Cecil.Pdb/AssemblyInfo.cs](symbols/pdb/Mono.Cecil.Pdb/AssemblyInfo.cs)

</details>



This document provides a comprehensive introduction to Mono.Cecil, its purpose as a .NET assembly manipulation library, and an overview of its core architectural systems. For detailed information about specific subsystems, see [Core Architecture](#2), [Working with Code](#3), [Debug Information](#4), and [Project Structure](#5).

## Purpose and Scope

Mono.Cecil is a library for generating and inspecting programs and libraries in the ECMA Common Intermediate Language (CIL) format. It enables developers to load existing managed assemblies, browse contained types, modify them programmatically, and save the modified assemblies back to disk. Cecil provides full support for generics and multiple debugging symbol formats.

The library serves as a foundation for tools that need to analyze, transform, or generate .NET assemblies without requiring the full .NET runtime or reflection system.

## Core Functionality

Mono.Cecil operates on .NET assemblies by providing a complete object model for the Portable Executable (PE) format and ECMA-335 metadata specification. The library can:

- **Read and Write Assemblies**: Load .NET assemblies from disk or streams and write modified versions back
- **Navigate Type Systems**: Browse types, methods, fields, properties, and events with full metadata access
- **Manipulate IL Code**: Read, modify, and generate Common Intermediate Language instructions
- **Handle Debug Information**: Process multiple debug symbol formats including Windows PDB, Mono MDB, and Portable PDB
- **Resolve Dependencies**: Locate and load referenced assemblies and resolve type references across assembly boundaries

## System Architecture Overview

The following diagram illustrates the major subsystems and their relationships within Mono.Cecil:

**High-Level System Architecture**

```mermaid
graph TB
    subgraph "Assembly_Processing" ["Assembly Processing Layer"]
        ModuleDefinition["ModuleDefinition"]
        AssemblyReader["AssemblyReader"]
        AssemblyWriter["AssemblyWriter"]
    end
    
    subgraph "PE_Layer" ["PE File Format Layer"]
        ImageReader["ImageReader"]
        ImageWriter["ImageWriter"]
        Image["Image"]
    end
    
    subgraph "Type_System" ["Type System"]
        TypeDefinition["TypeDefinition"]
        MethodDefinition["MethodDefinition"]
        FieldDefinition["FieldDefinition"]
        MetadataSystem["MetadataSystem"]
    end
    
    subgraph "CIL_Processing" ["CIL Processing"]
        MethodBody["MethodBody"]
        CodeReader["CodeReader"]
        CodeWriter["CodeWriter"]
        ILProcessor["ILProcessor"]
    end
    
    subgraph "Resolution" ["Import and Resolution"]
        MetadataResolver["MetadataResolver"]
        AssemblyResolver["AssemblyResolver"]
        MetadataImporter["MetadataImporter"]
        ReflectionImporter["ReflectionImporter"]
    end
    
    subgraph "Debug_Info" ["Debug Information"]
        ISymbolReader["ISymbolReader"]
        NativePdbReader["NativePdbReader"]
        MdbReader["MdbReader"]
        PortablePdbReader["PortablePdbReader"]
    end
    
    AssemblyReader --> ImageReader
    ImageReader --> Image
    Image --> ModuleDefinition
    ModuleDefinition --> MetadataSystem
    MetadataSystem --> TypeDefinition
    TypeDefinition --> MethodDefinition
    MethodDefinition --> MethodBody
    MethodBody --> CodeReader
    
    ModuleDefinition --> MetadataResolver
    ModuleDefinition --> MetadataImporter
    ModuleDefinition --> ReflectionImporter
    MetadataResolver --> AssemblyResolver
    
    ModuleDefinition --> ISymbolReader
    ISymbolReader --> NativePdbReader
    ISymbolReader --> MdbReader
    ISymbolReader --> PortablePdbReader
    
    ModuleDefinition --> AssemblyWriter
    AssemblyWriter --> ImageWriter
    CodeWriter --> ImageWriter
    MethodBody --> ILProcessor
```

Sources: [Mono.Cecil.nuspec:12-13]()

**Assembly Processing Pipeline**

```mermaid
flowchart TD
    Assembly_File["Assembly File (.dll/.exe)"] --> ImageReader["ImageReader"]
    ImageReader --> Parse_PE["Parse PE Headers"]
    Parse_PE --> Parse_CLI["Parse CLI Header"]
    Parse_CLI --> Parse_Metadata["Parse Metadata Tables"]
    Parse_Metadata --> Image_Object["Image"]
    
    Image_Object --> ModuleReader_CreateModule["ModuleReader.CreateModule()"]
    ModuleReader_CreateModule --> Reading_Mode{"Reading Mode?"}
    Reading_Mode -->|"Immediate"| ImmediateModuleReader["ImmediateModuleReader"]
    Reading_Mode -->|"Deferred"| DeferredModuleReader["DeferredModuleReader"]
    
    ImmediateModuleReader --> MetadataReader["MetadataReader"]
    DeferredModuleReader --> MetadataReader
    MetadataReader --> Parse_Types["Parse Types, Methods, Fields"]
    MetadataReader --> Parse_Attributes["Parse Custom Attributes"]
    
    Parse_Types --> ModuleDefinition["ModuleDefinition"]
    Parse_Attributes --> ModuleDefinition
    
    ModuleDefinition --> Type_System_Access["Type System Access"]
    ModuleDefinition --> Method_Body_Access["Method Body Access"]
    ModuleDefinition --> Debug_Info_Access["Debug Info Access"]
    
    Method_Body_Access --> CodeReader["CodeReader"]
    Debug_Info_Access --> Symbol_Readers["Symbol Readers"]
    
    ModuleDefinition --> AssemblyWriter["AssemblyWriter"]
    AssemblyWriter --> MetadataBuilder["MetadataBuilder"]
    MetadataBuilder --> Build_Heaps["Build Heaps & Tables"]
    Build_Heaps --> ImageWriter["ImageWriter"]
    ImageWriter --> Output_Assembly["Output Assembly"]
```

Sources: [Mono.Cecil.nuspec:12-13]()

## Library Distribution

Mono.Cecil is distributed as a NuGet package containing multiple assemblies targeting .NET Framework 4.0 and .NET Standard 2.0:

| Assembly | Purpose |
|----------|---------|
| `Mono.Cecil.dll` | Core assembly manipulation functionality |
| `Mono.Cecil.Rocks.dll` | Extension methods and utility functions |
| `Mono.Cecil.Pdb.dll` | Windows PDB debug symbol support |
| `Mono.Cecil.Mdb.dll` | Mono MDB debug symbol support |

The current version is 0.11.6.0, authored by Jb Evain and distributed under the MIT license. The library supports both immediate and deferred loading modes to optimize memory usage and performance based on use case requirements.

Sources: [Mono.Cecil.nuspec:4-5,12-13,22-40](), [ProjectInfo.cs:18-20](), [Mono.Cecil/AssemblyInfo.cs:15](), [rocks/Mono.Cecil.Rocks/AssemblyInfo.cs:14](), [symbols/pdb/Mono.Cecil.Pdb/AssemblyInfo.cs:14](), [symbols/mdb/Mono.Cecil.Mdb/AssemblyInfo.cs:14]()

## Key Design Principles

Mono.Cecil follows several architectural principles:

- **Lazy Loading**: Metadata can be loaded on-demand to reduce memory footprint
- **Extensibility**: Plugin architecture for symbol readers and custom processing
- **Format Compliance**: Full adherence to ECMA-335 and PE format specifications  
- **Cross-Platform**: Works across different .NET implementations and operating systems
- **Performance**: Optimized for both memory usage and processing speed

The library abstracts the complexity of the PE file format and metadata tables while providing a clean, strongly-typed API for assembly manipulation tasks.

Sources: [Mono.Cecil.nuspec:12-13,15]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil/AssemblyReader.cs](Mono.Cecil/AssemblyReader.cs)
- [Mono.Cecil/AssemblyWriter.cs](Mono.Cecil/AssemblyWriter.cs)
- [Mono.Cecil/MetadataSystem.cs](Mono.Cecil/MetadataSystem.cs)
- [Mono.Cecil/ModuleDefinition.cs](Mono.Cecil/ModuleDefinition.cs)
- [Mono.Cecil/TypeSystem.cs](Mono.Cecil/TypeSystem.cs)
- [Test/Mono.Cecil.Tests/TypeTests.cs](Test/Mono.Cecil.Tests/TypeTests.cs)
- [Test/Resources/assemblies/self-ref-typeref.dll](Test/Resources/assemblies/self-ref-typeref.dll)
- [Test/Resources/il/explicitthis.il](Test/Resources/il/explicitthis.il)

</details>



## Purpose and Scope

This document explains the fundamental architectural systems that form Mono.Cecil's core functionality and how they interact to provide .NET assembly manipulation capabilities. It covers the central object model, the reading/writing pipeline, metadata management, and type system integration.

For detailed information about specific subsystems, see [Assembly Processing](#2.1) for the PE file reading/writing mechanics, [Type System](#2.2) for the metadata object model, [PE File Format](#2.3) for low-level file format handling, and [Import and Resolution](#2.4) for cross-assembly reference resolution.

## Architecture Overview

Mono.Cecil's architecture centers around the `ModuleDefinition` class, which serves as the primary entry point and orchestrates all major subsystems. The architecture follows a layered approach where higher-level abstractions build upon lower-level PE file and metadata handling.

### High-Level System Organization

```mermaid
graph TB
    subgraph "Application Layer"
        Client["Client Applications"]
    end
    
    subgraph "Core Object Model"
        ModuleDefinition["ModuleDefinition<br/>Central assembly representation"]
        TypeDefinition["TypeDefinition<br/>Type metadata"]
        MethodDefinition["MethodDefinition<br/>Method metadata"] 
        FieldDefinition["FieldDefinition<br/>Field metadata"]
    end
    
    subgraph "Reading/Writing Pipeline"
        AssemblyReader["AssemblyReader<br/>PE file parsing"]
        AssemblyWriter["AssemblyWriter<br/>PE file generation"]
        ModuleReader["ModuleReader<br/>Metadata extraction"]
        MetadataBuilder["MetadataBuilder<br/>Metadata compilation"]
    end
    
    subgraph "Support Systems"
        MetadataSystem["MetadataSystem<br/>Metadata caching"]
        TypeSystem["TypeSystem<br/>Fundamental types"]
        ImportSystem["MetadataImporter<br/>Cross-assembly refs"]
    end
    
    subgraph "PE File Layer"
        Image["Image<br/>PE file representation"]
        ImageReader["ImageReader<br/>Low-level PE parsing"]
        ImageWriter["ImageWriter<br/>Low-level PE writing"]
    end
    
    Client --> ModuleDefinition
    ModuleDefinition --> TypeDefinition
    ModuleDefinition --> MethodDefinition
    ModuleDefinition --> FieldDefinition
    
    ModuleDefinition --> MetadataSystem
    ModuleDefinition --> TypeSystem
    ModuleDefinition --> ImportSystem
    
    AssemblyReader --> ModuleReader
    ModuleReader --> ModuleDefinition
    AssemblyReader --> ImageReader
    ImageReader --> Image
    
    ModuleDefinition --> AssemblyWriter
    AssemblyWriter --> MetadataBuilder
    AssemblyWriter --> ImageWriter
    
    Image --> ModuleDefinition
```

Sources: [Mono.Cecil/ModuleDefinition.cs:232-614](), [Mono.Cecil/AssemblyReader.cs:26-148](), [Mono.Cecil/AssemblyWriter.cs:73-182]()

## Central Module Representation

The `ModuleDefinition` class serves as the primary facade for all assembly manipulation operations. It maintains references to all major subsystems and provides both high-level convenience methods and low-level access to metadata structures.

### ModuleDefinition Core Structure

```mermaid
graph TB
    ModuleDefinition["ModuleDefinition"]
    
    subgraph "Core Data"
        Image["Image<br/>PE file representation"]
        MetadataSystem["MetadataSystem<br/>Metadata cache"]
        TypeSystem["TypeSystem<br/>Core type references"]
    end
    
    subgraph "Import/Resolution"
        AssemblyResolver["IAssemblyResolver<br/>Assembly location"]
        MetadataResolver["IMetadataResolver<br/>Type resolution"]
        MetadataImporter["IMetadataImporter<br/>Cross-module imports"]
        ReflectionImporter["IReflectionImporter<br/>System.Reflection imports"]
    end
    
    subgraph "Collections"
        Types["TypeDefinitionCollection<br/>Module types"]
        References["AssemblyNameReference[]<br/>Referenced assemblies"]
        Resources["Collection&lt;Resource&gt;<br/>Embedded resources"]
    end
    
    subgraph "Symbol Support"
        SymbolReader["ISymbolReader<br/>Debug information"]
        Documents["Collection&lt;Document&gt;<br/>Source files"]
    end
    
    ModuleDefinition --> Image
    ModuleDefinition --> MetadataSystem  
    ModuleDefinition --> TypeSystem
    
    ModuleDefinition --> AssemblyResolver
    ModuleDefinition --> MetadataResolver
    ModuleDefinition --> MetadataImporter
    ModuleDefinition --> ReflectionImporter
    
    ModuleDefinition --> Types
    ModuleDefinition --> References
    ModuleDefinition --> Resources
    
    ModuleDefinition --> SymbolReader
    ModuleDefinition --> Documents
```

Sources: [Mono.Cecil/ModuleDefinition.cs:232-278](), [Mono.Cecil/ModuleDefinition.cs:386-414]()

## Reading and Writing Pipeline

Mono.Cecil employs a sophisticated pipeline for transforming between PE files and the object model. The reading pipeline supports both immediate and deferred loading strategies, while the writing pipeline rebuilds metadata tables and PE structures from the object model.

### Assembly Reading Flow

```mermaid
flowchart TD
    PEFile["PE File<br/>(.dll/.exe)"]
    ImageReader["ImageReader<br/>Parse PE headers"]
    Image["Image<br/>PE representation"]
    
    ModuleReaderFactory["ModuleReader.CreateModule()"]
    ReadingMode{"ReadingMode?"}
    ImmediateReader["ImmediateModuleReader<br/>Load all metadata now"]
    DeferredReader["DeferredModuleReader<br/>Load on demand"]
    
    MetadataReader["MetadataReader<br/>Parse metadata tables"]
    ModuleDefinition["ModuleDefinition<br/>Complete object model"]
    
    SymbolReading["Symbol Reading<br/>Debug information"]
    
    PEFile --> ImageReader
    ImageReader --> Image
    Image --> ModuleReaderFactory
    
    ModuleReaderFactory --> ReadingMode
    ReadingMode -->|"ReadingMode.Immediate"| ImmediateReader
    ReadingMode -->|"ReadingMode.Deferred"| DeferredReader
    
    ImmediateReader --> MetadataReader
    DeferredReader --> MetadataReader
    
    MetadataReader --> ModuleDefinition
    ModuleDefinition --> SymbolReading
```

Sources: [Mono.Cecil/AssemblyReader.cs:61-90](), [Mono.Cecil/AssemblyReader.cs:137-147](), [Mono.Cecil/AssemblyReader.cs:150-164]()

### Assembly Writing Flow  

```mermaid
flowchart TD
    ModuleDefinition["ModuleDefinition<br/>Object model"]
    ModuleWriter["ModuleWriter.WriteModule()"]
    
    PreProcess["Preprocessing<br/>Resolve deferred metadata"]
    MetadataBuilder["MetadataBuilder<br/>Build metadata tables"]
    SymbolWriter["ISymbolWriter<br/>Generate debug info"]
    
    ImageWriter["ImageWriter<br/>Generate PE file"]
    OutputFile["Output PE File"]
    
    StrongName["Strong Name Signing<br/>(if required)"]
    
    ModuleDefinition --> ModuleWriter
    ModuleWriter --> PreProcess
    PreProcess --> MetadataBuilder
    MetadataBuilder --> SymbolWriter
    SymbolWriter --> ImageWriter
    ImageWriter --> OutputFile
    OutputFile --> StrongName
```

Sources: [Mono.Cecil/AssemblyWriter.cs:75-137](), [Mono.Cecil/AssemblyWriter.cs:139-150]()

## Metadata Management

The `MetadataSystem` class provides centralized management of all metadata entities within a module. It maintains arrays of definitions and implements efficient lookup mechanisms for resolving references between metadata elements.

### MetadataSystem Organization

```mermaid
graph TB
    MetadataSystem["MetadataSystem"]
    
    subgraph "Definition Arrays"
        Types["TypeDefinition[]<br/>All types in module"]
        Methods["MethodDefinition[]<br/>All methods"]
        Fields["FieldDefinition[]<br/>All fields"]
        MemberRefs["MemberReference[]<br/>External references"]
    end
    
    subgraph "Reference Arrays"
        AssemblyRefs["AssemblyNameReference[]<br/>Referenced assemblies"]
        ModuleRefs["ModuleReference[]<br/>Referenced modules"]
        TypeRefs["TypeReference[]<br/>External type references"]
    end
    
    subgraph "Relationship Maps"
        NestedTypes["Dictionary&lt;uint, Collection&lt;uint&gt;&gt;<br/>Nested type mappings"]
        Interfaces["Dictionary&lt;uint, Collection&lt;Row&gt;&gt;<br/>Interface implementations"]
        GenericConstraints["Dictionary&lt;uint, Collection&lt;Row&gt;&gt;<br/>Generic constraints"]
        CustomAttributes["Dictionary&lt;MetadataToken, Range[]&gt;<br/>Custom attributes"]
    end
    
    MetadataSystem --> Types
    MetadataSystem --> Methods
    MetadataSystem --> Fields
    MetadataSystem --> MemberRefs
    
    MetadataSystem --> AssemblyRefs
    MetadataSystem --> ModuleRefs
    MetadataSystem --> TypeRefs
    
    MetadataSystem --> NestedTypes
    MetadataSystem --> Interfaces  
    MetadataSystem --> GenericConstraints
    MetadataSystem --> CustomAttributes
```

Sources: [Mono.Cecil/MetadataSystem.cs:32-67](), [Mono.Cecil/MetadataSystem.cs:171-234]()

## Type System Integration

The `TypeSystem` class provides access to fundamental .NET types and handles the differences between modules that are core libraries versus those that reference external core libraries. It abstracts away the complexity of locating basic types like `System.Object` and `System.Int32`.

### TypeSystem Architecture

```mermaid
graph TB
    TypeSystem["TypeSystem<br/>(abstract)"]
    
    subgraph "Implementations"
        CoreTypeSystem["CoreTypeSystem<br/>For mscorlib/System.Private.CoreLib"]
        CommonTypeSystem["CommonTypeSystem<br/>For regular assemblies"]
    end
    
    subgraph "Fundamental Types"
        Object["Object<br/>System.Object"]
        String["String<br/>System.String"]
        Int32["Int32<br/>System.Int32"]
        Boolean["Boolean<br/>System.Boolean"]
        Void["Void<br/>System.Void"]
    end
    
    subgraph "Type Resolution"
        LookupTypeDefinition["LookupTypeDefinition()<br/>Search in current module"]
        LookupTypeForwarded["LookupTypeForwarded()<br/>Search in exported types"]
        CreateTypeReference["CreateTypeReference()<br/>Create external reference"]
    end
    
    TypeSystem --> CoreTypeSystem
    TypeSystem --> CommonTypeSystem
    
    TypeSystem --> Object
    TypeSystem --> String
    TypeSystem --> Int32
    TypeSystem --> Boolean
    TypeSystem --> Void
    
    CoreTypeSystem --> LookupTypeDefinition
    CoreTypeSystem --> LookupTypeForwarded
    CommonTypeSystem --> CreateTypeReference
```

Sources: [Mono.Cecil/TypeSystem.cs:17-131](), [Mono.Cecil/TypeSystem.cs:159-178](), [Mono.Cecil/TypeSystem.cs:207-277]()

# Core Architecture

This document explains the fundamental architectural systems that form Mono.Cecil's core functionality and how they interact to provide .NET assembly manipulation capabilities. It covers the central object model, the reading/writing pipeline, metadata management, and type system integration.

For detailed information about specific subsystems, see [Assembly Processing](#2.1) for the PE file reading/writing mechanics, [Type System](#2.2) for the metadata object model, [PE File Format](#2.3) for low-level file format handling, and [Import and Resolution](#2.4) for cross-assembly reference resolution.

## Architecture Overview

Mono.Cecil's architecture centers around the `ModuleDefinition` class, which serves as the primary entry point and orchestrates all major subsystems. The architecture follows a layered approach where higher-level abstractions build upon lower-level PE file and metadata handling.

### High-Level System Organization

```mermaid
graph TB
    subgraph "Application Layer"
        Client["Client Applications"]
    end
    
    subgraph "Core Object Model"
        ModuleDefinition["ModuleDefinition<br/>Central assembly representation"]
        TypeDefinition["TypeDefinition<br/>Type metadata"]
        MethodDefinition["MethodDefinition<br/>Method metadata"] 
        FieldDefinition["FieldDefinition<br/>Field metadata"]
    end
    
    subgraph "Reading/Writing Pipeline"
        AssemblyReader["AssemblyReader<br/>PE file parsing"]
        AssemblyWriter["AssemblyWriter<br/>PE file generation"]
        ModuleReader["ModuleReader<br/>Metadata extraction"]
        MetadataBuilder["MetadataBuilder<br/>Metadata compilation"]
    end
    
    subgraph "Support Systems"
        MetadataSystem["MetadataSystem<br/>Metadata caching"]
        TypeSystem["TypeSystem<br/>Fundamental types"]
        ImportSystem["MetadataImporter<br/>Cross-assembly refs"]
    end
    
    subgraph "PE File Layer"
        Image["Image<br/>PE file representation"]
        ImageReader["ImageReader<br/>Low-level PE parsing"]
        ImageWriter["ImageWriter<br/>Low-level PE writing"]
    end
    
    Client --> ModuleDefinition
    ModuleDefinition --> TypeDefinition
    ModuleDefinition --> MethodDefinition
    ModuleDefinition --> FieldDefinition
    
    ModuleDefinition --> MetadataSystem
    ModuleDefinition --> TypeSystem
    ModuleDefinition --> ImportSystem
    
    AssemblyReader --> ModuleReader
    ModuleReader --> ModuleDefinition
    AssemblyReader --> ImageReader
    ImageReader --> Image
    
    ModuleDefinition --> AssemblyWriter
    AssemblyWriter --> MetadataBuilder
    AssemblyWriter --> ImageWriter
    
    Image --> ModuleDefinition
```

Sources: [Mono.Cecil/ModuleDefinition.cs:232-614](), [Mono.Cecil/AssemblyReader.cs:26-148](), [Mono.Cecil/AssemblyWriter.cs:73-182]()

## Central Module Representation

The `ModuleDefinition` class serves as the primary facade for all assembly manipulation operations. It maintains references to all major subsystems and provides both high-level convenience methods and low-level access to metadata structures.

### ModuleDefinition Core Structure

```mermaid
graph TB
    ModuleDefinition["ModuleDefinition"]
    
    subgraph "Core Data"
        Image["Image<br/>PE file representation"]
        MetadataSystem["MetadataSystem<br/>Metadata cache"]
        TypeSystem["TypeSystem<br/>Core type references"]
    end
    
    subgraph "Import/Resolution"
        AssemblyResolver["IAssemblyResolver<br/>Assembly location"]
        MetadataResolver["IMetadataResolver<br/>Type resolution"]
        MetadataImporter["IMetadataImporter<br/>Cross-module imports"]
        ReflectionImporter["IReflectionImporter<br/>System.Reflection imports"]
    end
    
    subgraph "Collections"
        Types["TypeDefinitionCollection<br/>Module types"]
        References["AssemblyNameReference[]<br/>Referenced assemblies"]
        Resources["Collection&lt;Resource&gt;<br/>Embedded resources"]
    end
    
    subgraph "Symbol Support"
        SymbolReader["ISymbolReader<br/>Debug information"]
        Documents["Collection&lt;Document&gt;<br/>Source files"]
    end
    
    ModuleDefinition --> Image
    ModuleDefinition --> MetadataSystem  
    ModuleDefinition --> TypeSystem
    
    ModuleDefinition --> AssemblyResolver
    ModuleDefinition --> MetadataResolver
    ModuleDefinition --> MetadataImporter
    ModuleDefinition --> ReflectionImporter
    
    ModuleDefinition --> Types
    ModuleDefinition --> References
    ModuleDefinition --> Resources
    
    ModuleDefinition --> SymbolReader
    ModuleDefinition --> Documents
```

Sources: [Mono.Cecil/ModuleDefinition.cs:232-278](), [Mono.Cecil/ModuleDefinition.cs:386-414]()

## Reading and Writing Pipeline

Mono.Cecil employs a sophisticated pipeline for transforming between PE files and the object model. The reading pipeline supports both immediate and deferred loading strategies, while the writing pipeline rebuilds metadata tables and PE structures from the object model.

### Assembly Reading Flow

```mermaid
flowchart TD
    PEFile["PE File<br/>(.dll/.exe)"]
    ImageReader["ImageReader<br/>Parse PE headers"]
    Image["Image<br/>PE representation"]
    
    ModuleReaderFactory["ModuleReader.CreateModule()"]
    ReadingMode{"ReadingMode?"}
    ImmediateReader["ImmediateModuleReader<br/>Load all metadata now"]
    DeferredReader["DeferredModuleReader<br/>Load on demand"]
    
    MetadataReader["MetadataReader<br/>Parse metadata tables"]
    ModuleDefinition["ModuleDefinition<br/>Complete object model"]
    
    SymbolReading["Symbol Reading<br/>Debug information"]
    
    PEFile --> ImageReader
    ImageReader --> Image
    Image --> ModuleReaderFactory
    
    ModuleReaderFactory --> ReadingMode
    ReadingMode -->|"ReadingMode.Immediate"| ImmediateReader
    ReadingMode -->|"ReadingMode.Deferred"| DeferredReader
    
    ImmediateReader --> MetadataReader
    DeferredReader --> MetadataReader
    
    MetadataReader --> ModuleDefinition
    ModuleDefinition --> SymbolReading
```

Sources: [Mono.Cecil/AssemblyReader.cs:61-90](), [Mono.Cecil/AssemblyReader.cs:137-147](), [Mono.Cecil/AssemblyReader.cs:150-164]()

### Assembly Writing Flow  

```mermaid
flowchart TD
    ModuleDefinition["ModuleDefinition<br/>Object model"]
    ModuleWriter["ModuleWriter.WriteModule()"]
    
    PreProcess["Preprocessing<br/>Resolve deferred metadata"]
    MetadataBuilder["MetadataBuilder<br/>Build metadata tables"]
    SymbolWriter["ISymbolWriter<br/>Generate debug info"]
    
    ImageWriter["ImageWriter<br/>Generate PE file"]
    OutputFile["Output PE File"]
    
    StrongName["Strong Name Signing<br/>(if required)"]
    
    ModuleDefinition --> ModuleWriter
    ModuleWriter --> PreProcess
    PreProcess --> MetadataBuilder
    MetadataBuilder --> SymbolWriter
    SymbolWriter --> ImageWriter
    ImageWriter --> OutputFile
    OutputFile --> StrongName
```

Sources: [Mono.Cecil/AssemblyWriter.cs:75-137](), [Mono.Cecil/AssemblyWriter.cs:139-150]()

## Metadata Management

The `MetadataSystem` class provides centralized management of all metadata entities within a module. It maintains arrays of definitions and implements efficient lookup mechanisms for resolving references between metadata elements.

### MetadataSystem Organization

```mermaid
graph TB
    MetadataSystem["MetadataSystem"]
    
    subgraph "Definition Arrays"
        Types["TypeDefinition[]<br/>All types in module"]
        Methods["MethodDefinition[]<br/>All methods"]
        Fields["FieldDefinition[]<br/>All fields"]
        MemberRefs["MemberReference[]<br/>External references"]
    end
    
    subgraph "Reference Arrays"
        AssemblyRefs["AssemblyNameReference[]<br/>Referenced assemblies"]
        ModuleRefs["ModuleReference[]<br/>Referenced modules"]
        TypeRefs["TypeReference[]<br/>External type references"]
    end
    
    subgraph "Relationship Maps"
        NestedTypes["Dictionary&lt;uint, Collection&lt;uint&gt;&gt;<br/>Nested type mappings"]
        Interfaces["Dictionary&lt;uint, Collection&lt;Row&gt;&gt;<br/>Interface implementations"]
        GenericConstraints["Dictionary&lt;uint, Collection&lt;Row&gt;&gt;<br/>Generic constraints"]
        CustomAttributes["Dictionary&lt;MetadataToken, Range[]&gt;<br/>Custom attributes"]
    end
    
    MetadataSystem --> Types
    MetadataSystem --> Methods
    MetadataSystem --> Fields
    MetadataSystem --> MemberRefs
    
    MetadataSystem --> AssemblyRefs
    MetadataSystem --> ModuleRefs
    MetadataSystem --> TypeRefs
    
    MetadataSystem --> NestedTypes
    MetadataSystem --> Interfaces  
    MetadataSystem --> GenericConstraints
    MetadataSystem --> CustomAttributes
```

Sources: [Mono.Cecil/MetadataSystem.cs:32-67](), [Mono.Cecil/MetadataSystem.cs:171-234]()

## Type System Integration

The `TypeSystem` class provides access to fundamental .NET types and handles the differences between modules that are core libraries versus those that reference external core libraries. It abstracts away the complexity of locating basic types like `System.Object` and `System.Int32`.

### TypeSystem Architecture

```mermaid
graph TB
    TypeSystem["TypeSystem<br/>(abstract)"]
    
    subgraph "Implementations"
        CoreTypeSystem["CoreTypeSystem<br/>For mscorlib/System.Private.CoreLib"]
        CommonTypeSystem["CommonTypeSystem<br/>For regular assemblies"]
    end
    
    subgraph "Fundamental Types"
        Object["Object<br/>System.Object"]
        String["String<br/>System.String"]
        Int32["Int32<br/>System.Int32"]
        Boolean["Boolean<br/>System.Boolean"]
        Void["Void<br/>System.Void"]
    end
    
    subgraph "Type Resolution"
        LookupTypeDefinition["LookupTypeDefinition()<br/>Search in current module"]
        LookupTypeForwarded["LookupTypeForwarded()<br/>Search in exported types"]
        CreateTypeReference["CreateTypeReference()<br/>Create external reference"]
    end
    
    TypeSystem --> CoreTypeSystem
    TypeSystem --> CommonTypeSystem
    
    TypeSystem --> Object
    TypeSystem --> String
    TypeSystem --> Int32
    TypeSystem --> Boolean
    TypeSystem --> Void
    
    CoreTypeSystem --> LookupTypeDefinition
    CoreTypeSystem --> LookupTypeForwarded
    CommonTypeSystem --> CreateTypeReference
```

Sources: [Mono.Cecil/TypeSystem.cs:17-131](), [Mono.Cecil/TypeSystem.cs:159-178](), [Mono.Cecil/TypeSystem.cs:207-277]()

---

# Page: Assembly Processing

# Assembly Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil/AssemblyReader.cs](Mono.Cecil/AssemblyReader.cs)
- [Mono.Cecil/AssemblyWriter.cs](Mono.Cecil/AssemblyWriter.cs)
- [Mono.Cecil/ModuleDefinition.cs](Mono.Cecil/ModuleDefinition.cs)

</details>



Assembly Processing is the core system in Mono.Cecil responsible for reading .NET assemblies from Portable Executable (PE) files into memory representations and writing modified assemblies back to PE files. This system bridges the low-level PE file format with Mono.Cecil's high-level metadata object model.

For information about the underlying PE file parsing, see [PE File Format](#2.3). For details about the metadata object model created by assembly processing, see [Type System](#2.2).

## Core Components

The assembly processing system consists of three main subsystems: reading, central representation, and writing.

### Reading Pipeline

The reading pipeline converts PE files into `ModuleDefinition` objects through a multi-stage process:

```mermaid
flowchart TD
    PEFile["PE File (.dll/.exe)"] --> ImageReader["ImageReader"]
    ImageReader --> Image["Image"]
    Image --> ModuleReader["ModuleReader"]
    ModuleReader --> ImmediateReader["ImmediateModuleReader"]
    ModuleReader --> DeferredReader["DeferredModuleReader"]
    ImmediateReader --> MetadataReader["MetadataReader"]
    DeferredReader --> MetadataReader
    MetadataReader --> ModuleDefinition["ModuleDefinition"]
    
    ReaderParameters["ReaderParameters"] --> ModuleReader
    
    ModuleDefinition --> TypeDefinition["TypeDefinition"]
    ModuleDefinition --> MethodDefinition["MethodDefinition"] 
    ModuleDefinition --> FieldDefinition["FieldDefinition"]
```

Sources: [Mono.Cecil/AssemblyReader.cs:61-90](), [Mono.Cecil/ModuleDefinition.cs:1107-1160]()

### Central Representation

`ModuleDefinition` serves as the central hub for assembly manipulation, containing all metadata and providing access to types, methods, fields, and other assembly components:

```mermaid
classDiagram
    class ModuleDefinition {
        +Image image
        +MetadataSystem metadata_system
        +TypeSystem type_system
        +AssemblyDefinition assembly
        +Collection~TypeDefinition~ Types
        +Collection~AssemblyNameReference~ AssemblyReferences
        +Collection~Resource~ Resources
        +ReadingMode reading_mode
        +ReadModule() ModuleDefinition
        +Write() void
        +ImportReference() TypeReference
        +LookupToken() IMetadataTokenProvider
    }
    
    class ReaderParameters {
        +ReadingMode ReadingMode
        +IAssemblyResolver AssemblyResolver
        +ISymbolReaderProvider SymbolReaderProvider
        +Boolean ReadSymbols
        +Boolean InMemory
    }
    
    class WriterParameters {
        +ISymbolWriterProvider SymbolWriterProvider
        +Boolean WriteSymbols
        +Byte[] StrongNameKeyBlob
        +Boolean DeterministicMvid
    }
    
    ModuleDefinition --> ReaderParameters : "configured by"
    ModuleDefinition --> WriterParameters : "configured by"
```

Sources: [Mono.Cecil/ModuleDefinition.cs:232-279](), [Mono.Cecil/ModuleDefinition.cs:29-114](), [Mono.Cecil/ModuleDefinition.cs:180-230]()

### Writing Pipeline

The writing pipeline converts `ModuleDefinition` objects back into PE files:

```mermaid
flowchart TD
    ModuleDefinition["ModuleDefinition"] --> ModuleWriter["ModuleWriter"]
    ModuleWriter --> MetadataBuilder["MetadataBuilder"]
    MetadataBuilder --> TableHeapBuffer["TableHeapBuffer"]
    MetadataBuilder --> StringHeapBuffer["StringHeapBuffer"]
    MetadataBuilder --> BlobHeapBuffer["BlobHeapBuffer"]
    MetadataBuilder --> CodeWriter["CodeWriter"]
    
    MetadataBuilder --> ImageWriter["ImageWriter"]
    ImageWriter --> PEFile["Output PE File"]
    
    WriterParameters["WriterParameters"] --> ModuleWriter
    ISymbolWriter["ISymbolWriter"] --> MetadataBuilder
```

Sources: [Mono.Cecil/AssemblyWriter.cs:73-137](), [Mono.Cecil/AssemblyWriter.cs:826-947]()

## Reading Modes

Mono.Cecil supports two reading modes that control when metadata is loaded into memory:

| Mode | Description | Use Case |
|------|-------------|----------|
| `ReadingMode.Immediate` | Loads all metadata immediately | Fast random access, full assembly manipulation |
| `ReadingMode.Deferred` | Loads metadata on-demand | Memory efficient, read-only scenarios |

The mode is controlled through `ReaderParameters` and affects the `ModuleReader` implementation used:

```mermaid
graph TD
    ReaderParameters["ReaderParameters.ReadingMode"] --> ModuleReader["ModuleReader.CreateModuleReader()"]
    ModuleReader --> ImmediateMode{"`ReadingMode.Immediate`"}
    ModuleReader --> DeferredMode{"`ReadingMode.Deferred`"}
    
    ImmediateMode --> ImmediateModuleReader["ImmediateModuleReader"]
    DeferredMode --> DeferredModuleReader["DeferredModuleReader"]
    
    ImmediateModuleReader --> ReadModule["ReadModule(resolve_attributes: true)"]
    DeferredModuleReader --> ReadManifest["ReadModuleManifest()"]
```

Sources: [Mono.Cecil/AssemblyReader.cs:137-147](), [Mono.Cecil/AssemblyReader.cs:150-165](), [Mono.Cecil/AssemblyReader.cs:429-444]()

## Key Classes and Responsibilities

### ModuleReader Hierarchy

The `ModuleReader` abstract class defines the reading contract, with concrete implementations handling different loading strategies:

- **`ModuleReader`** - Abstract base class defining reading interface [Mono.Cecil/AssemblyReader.cs:26-148]()
- **`ImmediateModuleReader`** - Loads all metadata immediately [Mono.Cecil/AssemblyReader.cs:150-427]()
- **`DeferredModuleReader`** - Minimal loading for on-demand access [Mono.Cecil/AssemblyReader.cs:429-444]()

### MetadataReader

`MetadataReader` provides low-level access to metadata tables and handles the actual parsing of CLI metadata:

```mermaid
classDiagram
    class MetadataReader {
        +Image image
        +ModuleDefinition module
        +MetadataSystem metadata
        +CodeReader code
        +ReadAssemblyReferences() Collection~AssemblyNameReference~
        +ReadTypes() TypeDefinitionCollection
        +ReadMethods() Collection~MethodDefinition~
        +ReadFields() Collection~FieldDefinition~
        +LookupToken() IMetadataTokenProvider
    }
    
    class MetadataSystem {
        +TypeDefinition[] Types
        +MethodDefinition[] Methods
        +FieldDefinition[] Fields
        +GetTypeDefinition() TypeDefinition
        +AddTypeDefinition() void
    }
    
    MetadataReader --> MetadataSystem : "populates"
```

Sources: [Mono.Cecil/AssemblyReader.cs:446-474](), [Mono.Cecil/AssemblyReader.cs:802-821]()

### MetadataBuilder and Writing

The writing process is handled by `MetadataBuilder`, which converts the object model back into metadata tables:

```mermaid
flowchart LR
    ModuleDefinition["ModuleDefinition"] --> BuildMetadata["MetadataBuilder.BuildMetadata()"]
    BuildMetadata --> BuildModule["BuildModule()"]
    BuildModule --> BuildTypes["BuildTypes()"]
    BuildModule --> BuildAssembly["BuildAssembly()"]
    
    BuildTypes --> AttachTokens["AttachTokens()"]
    BuildTypes --> AddTypes["AddTypes()"]
    BuildTypes --> AddGenericParameters["AddGenericParameters()"]
    
    AddTypes --> TypeDefTable["TypeDefTable"]
    AddTypes --> FieldTable["FieldTable"] 
    AddTypes --> MethodTable["MethodTable"]
```

Sources: [Mono.Cecil/AssemblyWriter.cs:1032-1079](), [Mono.Cecil/AssemblyWriter.cs:1288-1296]()

## Assembly Creation and Parameters

### Creating New Assemblies

New assemblies are created through `ModuleDefinition.CreateModule()`:

```csharp
// Create a new DLL module
var module = ModuleDefinition.CreateModule("MyAssembly", ModuleKind.Dll);

// Create with custom parameters
var parameters = new ModuleParameters {
    Kind = ModuleKind.Dll,
    Runtime = TargetRuntime.Net_4_0,
    Architecture = TargetArchitecture.I386
};
var module = ModuleDefinition.CreateModule("MyAssembly", parameters);
```

Sources: [Mono.Cecil/ModuleDefinition.cs:1018-1061]()

### Reading Assemblies

Assemblies are read through static methods on `ModuleDefinition`:

```csharp
// Simple reading
var module = ModuleDefinition.ReadModule("assembly.dll");

// With parameters
var parameters = new ReaderParameters {
    ReadingMode = ReadingMode.Immediate,
    ReadSymbols = true,
    InMemory = true
};
var module = ModuleDefinition.ReadModule("assembly.dll", parameters);
```

Sources: [Mono.Cecil/ModuleDefinition.cs:1107-1160]()

### Writing Assemblies

Modified assemblies are written back through `Write()` methods:

```csharp
// Write to file
module.Write("modified-assembly.dll");

// Write with parameters
var parameters = new WriterParameters {
    WriteSymbols = true,
    DeterministicMvid = true
};
module.Write("modified-assembly.dll", parameters);
```

Sources: [Mono.Cecil/ModuleDefinition.cs:1162-1199]()

## Symbol Information Integration

Assembly processing integrates with debug symbol readers and writers through provider interfaces:

```mermaid
graph TB
    ModuleDefinition --> SymbolReaderProvider["ISymbolReaderProvider"]
    SymbolReaderProvider --> PdbProvider["NativePdbReaderProvider"]
    SymbolReaderProvider --> MdbProvider["MdbReaderProvider"] 
    SymbolReaderProvider --> PortableProvider["PortablePdbReaderProvider"]
    
    ModuleDefinition --> SymbolWriterProvider["ISymbolWriterProvider"]
    SymbolWriterProvider --> PdbWriter["NativePdbWriter"]
    SymbolWriterProvider --> PortableWriter["PortablePdbWriter"]
```

Sources: [Mono.Cecil/AssemblyReader.cs:92-118](), [Mono.Cecil/AssemblyWriter.cs:152-161]()

The assembly processing system automatically detects and loads appropriate symbol readers based on available debug information, providing seamless integration between assembly metadata and debugging information.

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.Metadata/ElementType.cs](Mono.Cecil.Metadata/ElementType.cs)
- [Mono.Cecil/FieldDefinition.cs](Mono.Cecil/FieldDefinition.cs)
- [Mono.Cecil/FunctionPointerType.cs](Mono.Cecil/FunctionPointerType.cs)
- [Mono.Cecil/GenericParameter.cs](Mono.Cecil/GenericParameter.cs)
- [Mono.Cecil/GenericParameterAttributes.cs](Mono.Cecil/GenericParameterAttributes.cs)
- [Mono.Cecil/MemberReference.cs](Mono.Cecil/MemberReference.cs)
- [Mono.Cecil/MetadataSystem.cs](Mono.Cecil/MetadataSystem.cs)
- [Mono.Cecil/MethodDefinition.cs](Mono.Cecil/MethodDefinition.cs)
- [Mono.Cecil/MethodImplAttributes.cs](Mono.Cecil/MethodImplAttributes.cs)
- [Mono.Cecil/TypeDefinition.cs](Mono.Cecil/TypeDefinition.cs)
- [Mono.Cecil/TypeReference.cs](Mono.Cecil/TypeReference.cs)
- [Mono.Cecil/TypeSpecification.cs](Mono.Cecil/TypeSpecification.cs)
- [Mono.Cecil/TypeSystem.cs](Mono.Cecil/TypeSystem.cs)
- [Test/Mono.Cecil.Tests/TypeTests.cs](Test/Mono.Cecil.Tests/TypeTests.cs)
- [Test/Resources/assemblies/self-ref-typeref.dll](Test/Resources/assemblies/self-ref-typeref.dll)
- [Test/Resources/il/explicitthis.il](Test/Resources/il/explicitthis.il)

</details>



The Type System is Mono.Cecil's object model for representing .NET type metadata, including type definitions, type references, generic parameters, and type specifications. This system provides the foundation for working with .NET types, their members (methods and fields), and their relationships within assemblies.

For information about how types are loaded from PE files, see [PE File Format](#2.3). For details on assembly-level processing that uses these types, see [Assembly Processing](#2.1).

## Type Hierarchy Overview

Mono.Cecil's type system is built around a hierarchy of classes that represent different kinds of types in the .NET metadata model.

### Core Type Classes

```mermaid
classDiagram
    direction TB
    
    class MemberReference {
        +string Name
        +TypeReference DeclaringType
        +MetadataToken MetadataToken
        +ModuleDefinition Module
        +FullName string
    }
    
    class TypeReference {
        +string Namespace
        +bool IsValueType
        +IMetadataScope Scope
        +Collection~GenericParameter~ GenericParameters
        +MetadataType MetadataType
        +Resolve() TypeDefinition
    }
    
    class TypeDefinition {
        +TypeAttributes Attributes
        +TypeReference BaseType
        +Collection~MethodDefinition~ Methods
        +Collection~FieldDefinition~ Fields
        +Collection~PropertyDefinition~ Properties
        +Collection~EventDefinition~ Events
        +Collection~TypeDefinition~ NestedTypes
    }
    
    class TypeSpecification {
        +TypeReference ElementType
        +GetElementType() TypeReference
    }
    
    class GenericParameter {
        +int Position
        +GenericParameterType Type
        +IGenericParameterProvider Owner
        +Collection~GenericParameterConstraint~ Constraints
    }
    
    MemberReference <|-- TypeReference
    TypeReference <|-- TypeDefinition
    TypeReference <|-- TypeSpecification
    TypeReference <|-- GenericParameter
    
    TypeSpecification <|-- ArrayType["ArrayType"]
    TypeSpecification <|-- PointerType["PointerType"] 
    TypeSpecification <|-- ByReferenceType["ByReferenceType"]
    TypeSpecification <|-- FunctionPointerType["FunctionPointerType"]
    TypeSpecification <|-- GenericInstanceType["GenericInstanceType"]
```

**Core Type System Classes**
- `TypeReference` serves as the base class for all type representations
- `TypeDefinition` represents complete type definitions with full metadata  
- `TypeSpecification` represents derived types like arrays and pointers
- `GenericParameter` represents generic type and method parameters

Sources: [Mono.Cecil/TypeReference.cs:52-282](), [Mono.Cecil/TypeDefinition.cs:19-509](), [Mono.Cecil/TypeSpecification.cs:17-67](), [Mono.Cecil/GenericParameter.cs:19-222]()

### Type vs Definition Distinction

```mermaid
graph TD
    TR["TypeReference"] --> |"Resolve()"| TD["TypeDefinition"]
    TD --> |"IsDefinition = true"| TD
    TR --> |"IsDefinition = false"| TR
    
    subgraph "External References"
        TR1["TypeReference<br/>System.String"]
        TR2["TypeReference<br/>MyLibrary.MyClass"]
    end
    
    subgraph "Local Definitions"  
        TD1["TypeDefinition<br/>MyClass"]
        TD2["TypeDefinition<br/>MyStruct"]
    end
    
    TR1 --> |"Cross-assembly"| TD1
    TR2 --> |"Same assembly"| TD2
```

The type system distinguishes between type references (which may point to types in other assemblies) and type definitions (which represent types fully defined in the current module). The `IsDefinition` property and `Resolve()` method facilitate navigation between these concepts.

Sources: [Mono.Cecil/TypeReference.cs:274-281](), [Mono.Cecil/TypeDefinition.cs:465-467]()

## Core Type Management 

### MetadataSystem

The `MetadataSystem` class manages arrays of all metadata entities and provides lookup functionality for types, methods, and fields by their metadata tokens.

```mermaid
graph TB
    subgraph MS["MetadataSystem"]
        TA["TypeDefinition[] Types"]
        TR["TypeReference[] TypeReferences"] 
        MA["MethodDefinition[] Methods"]
        FA["FieldDefinition[] Fields"]
        MR["MemberReference[] MemberReferences"]
    end
    
    subgraph "Lookup Methods"
        GTD["GetTypeDefinition(uint rid)"]
        GTR["GetTypeReference(uint rid)"]
        GMD["GetMethodDefinition(uint rid)"]
        GFD["GetFieldDefinition(uint rid)"]
    end
    
    subgraph "Metadata Tables"
        TT["TypeDef Table"]
        TR_T["TypeRef Table"] 
        MT["Method Table"]
        FT["Field Table"]
    end
    
    TT --> TA
    TR_T --> TR
    MT --> MA  
    FT --> FA
    
    GTD --> TA
    GTR --> TR
    GMD --> MA
    GFD --> FA
```

The `MetadataSystem` provides direct access to metadata entities through RID (Row ID) based lookups, supporting both immediate and deferred loading modes.

Sources: [Mono.Cecil/MetadataSystem.cs:32-381](), [Mono.Cecil/MetadataSystem.cs:171-234]()

### TypeSystem for Core Types

The abstract `TypeSystem` class provides access to fundamental .NET types like `System.Object`, `System.String`, and primitive types.

```mermaid
classDiagram
    direction TB
    
    class TypeSystem {
        <<abstract>>
        +ModuleDefinition module
        +TypeReference Object
        +TypeReference String  
        +TypeReference Int32
        +TypeReference Boolean
        +LookupType(namespace, name) TypeReference
    }
    
    class CoreTypeSystem {
        +LookupType(namespace, name) TypeReference
        +LookupTypeDefinition(namespace, name) TypeReference
        +LookupTypeForwarded(namespace, name) TypeReference
    }
    
    class CommonTypeSystem {
        +AssemblyNameReference core_library
        +GetCoreLibraryReference() AssemblyNameReference
        +CreateTypeReference(namespace, name) TypeReference
    }
    
    TypeSystem <|-- CoreTypeSystem
    TypeSystem <|-- CommonTypeSystem
    
    CoreTypeSystem --> |"For mscorlib/core library"| CoreTypeSystem
    CommonTypeSystem --> |"For regular assemblies"| CommonTypeSystem
```

- `CoreTypeSystem` is used when the module being processed is itself a core library
- `CommonTypeSystem` is used for regular assemblies that reference external core libraries  
- Both provide lazy initialization of common types through properties like `Object`, `String`, `Int32`

Sources: [Mono.Cecil/TypeSystem.cs:17-331](), [Mono.Cecil/TypeSystem.cs:159-165]()

## Type Resolution and Metadata

### Primitive Type Handling

```mermaid
graph TB
    subgraph "Primitive Type Detection"
        TRF["TryGetPrimitiveElementType()"] --> PTM["primitive_value_types Map"]
        PTM --> |"System.Int32"| I32["ElementType.I4, IsValueType=true"]
        PTM --> |"System.String"| STR["ElementType.String, IsValueType=false"] 
        PTM --> |"System.Boolean"| BOL["ElementType.Boolean, IsValueType=true"]
    end
    
    subgraph "Type Processing"
        TR["TypeReference"] --> |"TryProcessPrimitiveTypeReference()"| ETY["etype = ElementType"] 
        ETY --> IVT["IsValueType = bool"]
        IVT --> MT["MetadataType Property"]
    end
    
    TRF --> TR
```

The `MetadataSystem` includes logic to automatically detect and properly configure primitive types from the `System` namespace, setting their `ElementType` and value type status.

Sources: [Mono.Cecil/MetadataSystem.cs:96-135](), [Mono.Cecil/MetadataSystem.cs:68-94]()

### Metadata Token Resolution

Each type, method, and field has a `MetadataToken` that uniquely identifies it within the assembly metadata tables. The `MetadataSystem` uses these tokens for efficient lookups.

```mermaid
graph LR
    subgraph "Token Structure"
        TT["TokenType<br/>(TypeDef, TypeRef, etc.)"] 
        RID["RID<br/>(Row ID)"]
        TT --> MT["MetadataToken"]
        RID --> MT
    end
    
    subgraph "Resolution Process"
        MT --> MS["MetadataSystem"]
        MS --> |"GetTypeDefinition(rid)"| TD["TypeDefinition"]
        MS --> |"GetMethodDefinition(rid)"| MD["MethodDefinition"] 
        MS --> |"GetFieldDefinition(rid)"| FD["FieldDefinition"]
    end
```

Sources: [Mono.Cecil/MetadataSystem.cs:163-234](), [Mono.Cecil/TypeDefinition.cs:483]()

## Generic Types

### Generic Parameters

Generic parameters represent placeholder types in generic type and method definitions. They are managed through the `GenericParameter` class.

```mermaid
graph TB
    subgraph "Generic Parameter Properties"
        GP["GenericParameter"] --> POS["Position: int"]
        GP --> TYPE["Type: GenericParameterType<br/>(Type or Method)"]
        GP --> OWN["Owner: IGenericParameterProvider"]
        GP --> CONS["Constraints: Collection<GenericParameterConstraint>"]
    end
    
    subgraph "Generic Parameter Types"
        TYPE --> VAR["ElementType.Var<br/>(Type parameter)"]
        TYPE --> MVAR["ElementType.MVar<br/>(Method parameter)"]
    end
    
    subgraph "Constraint Types"
        CONS --> REF["ReferenceTypeConstraint"]
        CONS --> VAL["NotNullableValueTypeConstraint"] 
        CONS --> CTOR["DefaultConstructorConstraint"]
        CONS --> CUSTOM["Custom Type Constraints"]
    end
```

Generic parameters can belong to either types or methods, have positional ordering, and support various constraint types to restrict the types that can be substituted.

Sources: [Mono.Cecil/GenericParameter.cs:19-222](), [Mono.Cecil/GenericParameter.cs:153-171]()

### Generic Collections

```mermaid
classDiagram
    direction TB
    
    class GenericParameterCollection {
        +IGenericParameterProvider owner
        +OnAdd(item, index)
        +OnRemove(item, index)
        +UpdateGenericParameter(item, index)
    }
    
    class GenericParameterConstraintCollection {
        +GenericParameter generic_parameter
        +OnAdd(item, index)
        +OnSet(item, index)
        +OnRemove(item, index)
    }
    
    GenericParameterCollection --> |"Manages"| GenericParameter
    GenericParameterConstraintCollection --> |"Manages"| GenericParameterConstraint
```

Both collections automatically maintain parent-child relationships and update position information when items are added or removed.

Sources: [Mono.Cecil/GenericParameter.cs:224-273](), [Mono.Cecil/GenericParameter.cs:332-366]()

## Type Specifications

Type specifications represent derived types built from other types, such as arrays, pointers, and generic instances.

### Type Specification Hierarchy

```mermaid
graph TB
    subgraph "TypeSpecification Derivatives"
        TS["TypeSpecification"] --> AT["ArrayType<br/>T[]"]
        TS --> PT["PointerType<br/>T*"]
        TS --> BRT["ByReferenceType<br/>ref T"]
        TS --> FPT["FunctionPointerType<br/>delegate*"]
        TS --> GIT["GenericInstanceType<br/>List<T>"]
        TS --> OPT["OptionalModifierType"]
        TS --> RMT["RequiredModifierType"]
        TS --> PIN["PinnedType"]
    end
    
    subgraph "Common Properties"
        TS --> ET["ElementType: TypeReference"]
        ET --> |"GetElementType()"| BT["Base Type"]
    end
```

All type specifications wrap an underlying `ElementType` and delegate most properties to it while adding their own specialized behavior.

Sources: [Mono.Cecil/TypeSpecification.cs:17-67](), [Mono.Cecil/FunctionPointerType.cs:18-111]()

### Function Pointer Types

Function pointer types represent unmanaged function pointers with specific signatures.

```mermaid
graph TB
    subgraph "FunctionPointerType Structure"
        FPT["FunctionPointerType"] --> MR["MethodReference function"]
        MR --> RT["ReturnType"]
        MR --> PARAMS["Parameters Collection"]
        MR --> CC["CallingConvention"]
        MR --> HT["HasThis / ExplicitThis"]
    end
    
    subgraph "Usage Example"
        CODE["delegate* unmanaged<int, int, int>"] --> FPT
        FPT --> |"ReturnType"| INT["System.Int32"]
        FPT --> |"Parameters[0]"| P1["int param1"]
        FPT --> |"Parameters[1]"| P2["int param2"]
    end
```

Sources: [Mono.Cecil/FunctionPointerType.cs:18-111]()

## Integration with Assembly Processing

### Type-Member Relationships

```mermaid
graph TB
    subgraph "TypeDefinition Composition"
        TD["TypeDefinition"] --> METHODS["Methods: Collection<MethodDefinition>"]
        TD --> FIELDS["Fields: Collection<FieldDefinition>"]
        TD --> PROPS["Properties: Collection<PropertyDefinition>"]
        TD --> EVENTS["Events: Collection<EventDefinition>"]
        TD --> NESTED["NestedTypes: Collection<TypeDefinition>"]
    end
    
    subgraph "Lazy Loading"
        METHODS --> |"HasImage?"| READ_M["Module.Read(ReadMethods)"]
        FIELDS --> |"HasImage?"| READ_F["Module.Read(ReadFields)"]
        PROPS --> |"HasImage?"| READ_P["Module.Read(ReadProperties)"]
    end
    
    subgraph "Range Management"
        TD --> MR["methods_range: Range"]
        TD --> FR["fields_range: Range"]
        MR --> MS["MetadataSystem"]
        FR --> MS
    end
```

Types maintain collections of their members with support for both immediate and deferred loading from the underlying PE file metadata.

Sources: [Mono.Cecil/TypeDefinition.cs:163-183](), [Mono.Cecil/TypeDefinition.cs:185-205]()

### MetadataSystem Integration

```mermaid
sequenceDiagram
    participant Client
    participant ModuleDefinition
    participant MetadataSystem  
    participant TypeDefinition
    
    Client->>ModuleDefinition: GetType("MyClass")
    ModuleDefinition->>MetadataSystem: GetTypeDefinition(rid)
    MetadataSystem->>TypeDefinition: Return cached or create new
    TypeDefinition->>MetadataSystem: Access Methods/Fields via ranges
    MetadataSystem->>TypeDefinition: Return member collections
    TypeDefinition->>Client: Fully populated type
```

The integration ensures that types, methods, and fields are consistently managed through the metadata system while supporting lazy loading for performance.

Sources: [Mono.Cecil/MetadataSystem.cs:171-182](), [Mono.Cecil/MetadataSystem.cs:352-380]()

---

# Page: PE File Format

# PE File Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.PE/Image.cs](Mono.Cecil.PE/Image.cs)
- [Mono.Cecil.PE/ImageReader.cs](Mono.Cecil.PE/ImageReader.cs)
- [Mono.Cecil.PE/ImageWriter.cs](Mono.Cecil.PE/ImageWriter.cs)
- [Mono.Cecil/ModuleKind.cs](Mono.Cecil/ModuleKind.cs)
- [Test/Mono.Cecil.Tests/ImageReadTests.cs](Test/Mono.Cecil.Tests/ImageReadTests.cs)
- [Test/Resources/assemblies/anycpu32bitpreferred.exe](Test/Resources/assemblies/anycpu32bitpreferred.exe)

</details>



This section covers Mono.Cecil's low-level Portable Executable (PE) file format handling, which provides the foundation for reading and writing .NET assemblies. The PE format is the standard executable file format for Windows, and all .NET assemblies (.exe, .dll) are stored in PE format with additional CLI metadata.

For information about the higher-level assembly processing that builds on top of PE handling, see [Assembly Processing](#2.1). For working with the metadata content within PE files, see [Type System](#2.2).

## PE File Structure Overview

The Portable Executable format consists of several key components that Mono.Cecil must parse and generate:

```mermaid
graph TD
    subgraph "PE File Structure"
        DOSHeader["DOSHeader<br/>\"MZ signature\""]
        PEHeader["PEFileHeader<br/>\"PE signature + COFF header\""]  
        OptionalHeader["OptionalHeaders<br/>\"PE32/PE32+ specific data\""]
        SectionHeaders["SectionHeaders<br/>\"Directory of sections\""]
        
        subgraph "Sections"
            TextSection[".text<br/>\"Code and metadata\""]
            RsrcSection[".rsrc<br/>\"Win32 resources\""]
            RelocSection[".reloc<br/>\"Base relocations\""]
        end
        
        subgraph "CLI Content in .text"
            CLIHeader["CLIHeader<br/>\".NET specific header\""]
            Metadata["Metadata<br/>\"Type system tables\""]
            ILCode["IL Code<br/>\"Method bodies\""]
        end
    end
    
    DOSHeader --> PEHeader
    PEHeader --> OptionalHeader  
    OptionalHeader --> SectionHeaders
    SectionHeaders --> TextSection
    SectionHeaders --> RsrcSection
    SectionHeaders --> RelocSection
    TextSection --> CLIHeader
    TextSection --> Metadata
    TextSection --> ILCode
```

Sources: [Mono.Cecil.PE/ImageReader.cs:45-295](), [Mono.Cecil.PE/ImageWriter.cs:157-317]()

## Reading PE Files

The `ImageReader` class handles parsing PE files from binary streams into Cecil's object model:

```mermaid
flowchart TD
    Start["Stream + FileName"] --> ImageReader["ImageReader<br/>constructor"]
    ImageReader --> ReadImage["ReadImage()"]
    
    ReadImage --> ReadDOS["Read DOS Header<br/>\"Check MZ signature\""]
    ReadDOS --> ReadPE["Read PE File Header<br/>\"Architecture, sections count\""] 
    ReadPE --> ReadOptional["ReadOptionalHeaders()<br/>\"Subsystem, characteristics\""]
    ReadOptional --> ReadSections["ReadSections()<br/>\"Parse section table\""]
    ReadSections --> ReadCLI["ReadCLIHeader()<br/>\"Find metadata location\""]
    ReadCLI --> ReadMeta["ReadMetadata()<br/>\"Parse metadata streams\""]
    ReadMeta --> ReadDebug["ReadDebugHeader()<br/>\"Debug information\""]
    ReadDebug --> ImageObject["Image object<br/>\"Complete PE representation\""]
    
    subgraph "Metadata Parsing"
        ReadMeta --> TableHeap["TableHeap<br/>\"#~ or #- stream\""]
        ReadMeta --> StringHeap["StringHeap<br/>\"#Strings stream\""] 
        ReadMeta --> BlobHeap["BlobHeap<br/>\"#Blob stream\""]
        ReadMeta --> GuidHeap["GuidHeap<br/>\"#GUID stream\""]
        ReadMeta --> UserStringHeap["UserStringHeap<br/>\"#US stream\""]
        ReadMeta --> PdbHeap["PdbHeap<br/>\"#Pdb stream\""]
    end
```

The `ImageReader` performs validation at each step, throwing `BadImageFormatException` for invalid PE files. Key validation points include checking the DOS signature (0x5a4d), PE signature (0x00004550), and ensuring the CLI header exists for .NET assemblies.

Sources: [Mono.Cecil.PE/ImageReader.cs:22-796](), [Mono.Cecil.PE/ImageReader.cs:45-95](), [Mono.Cecil.PE/ImageReader.cs:373-407]()

## Writing PE Files  

The `ImageWriter` class generates PE files from Cecil's object model:

```mermaid
flowchart TD
    Start["ModuleDefinition +<br/>MetadataBuilder"] --> ImageWriter["ImageWriter<br/>constructor"]
    ImageWriter --> BuildSections["BuildSections()<br/>\"Plan .text, .rsrc, .reloc\""]
    BuildSections --> WriteImage["WriteImage()"]
    
    WriteImage --> WriteDOS["WriteDOSHeader()<br/>\"Standard DOS stub\""]
    WriteDOS --> WritePEFile["WritePEFileHeader()<br/>\"Architecture, characteristics\""]
    WritePEFile --> WriteOptional["WriteOptionalHeaders()<br/>\"Entry point, data directories\""]
    WriteOptional --> WriteSectionHdrs["WriteSectionHeaders()<br/>\"Section table\""]
    WriteSectionHdrs --> WriteText["WriteText()<br/>\"Main .text section\""]
    WriteText --> WriteRsrc["WriteRsrc()<br/>\"Win32 resources\""]
    WriteRsrc --> WriteReloc["WriteReloc()<br/>\"Base relocations\""]
    
    subgraph "Text Section Content"
        WriteText --> WriteCLI["Write CLI Header<br/>\"Point to metadata\""]
        WriteText --> WriteMetadataHdr["WriteMetadataHeader()<br/>\"Stream directory\""]
        WriteText --> WriteMetadata["WriteMetadata()<br/>\"All metadata heaps\""]
        WriteText --> WriteDebugDir["Write Debug Directory<br/>\"PDB information\""]
    end
```

The writer uses several constants for PE structure alignment and addressing:

| Constant | Value | Purpose |
|----------|-------|---------|
| `file_alignment` | 0x200 | File sector alignment (512 bytes) |
| `section_alignment` | 0x2000 | Memory section alignment (8KB) |
| `image_base` | 0x00400000 | Default load address |
| `text_rva` | 0x2000 | Virtual address of .text section |

Sources: [Mono.Cecil.PE/ImageWriter.cs:21-866](), [Mono.Cecil.PE/ImageWriter.cs:34-40](), [Mono.Cecil.PE/ImageWriter.cs:681-693]()

## In-Memory PE Representation

The `Image` class provides the in-memory representation of a parsed PE file:

```mermaid
classDiagram
    class Image {
        +Disposable~Stream~ Stream
        +string FileName
        +ModuleKind Kind
        +TargetArchitecture Architecture
        +Section[] Sections
        +StringHeap StringHeap
        +BlobHeap BlobHeap
        +TableHeap TableHeap
        +ResolveVirtualAddress(rva)
        +GetSectionAtVirtualAddress(rva)
        +GetTableIndexSize(table)
    }
    
    class Section {
        +string Name
        +uint VirtualAddress
        +uint SizeOfRawData
        +uint PointerToRawData
    }
    
    class DataDirectory {
        +uint VirtualAddress
        +uint Size
        +bool IsZero
    }
    
    Image *-- "1..*" Section
    Image *-- "0..*" DataDirectory : "Win32Resources, Debug, etc"
    
    class BinaryStreamReader {
        +ReadUInt32()
        +ReadBytes(count)
        +MoveTo(position)
    }
    
    class BinaryStreamWriter {
        +WriteUInt32(value)
        +WriteBytes(data)
        +Flush()
    }
    
    ImageReader --|> BinaryStreamReader
    ImageWriter --|> BinaryStreamWriter
    ImageReader --> Image : creates
    ImageWriter --> Image : consumes
```

The `Image` class provides methods for navigating the PE structure:

- `ResolveVirtualAddress(rva)` - Converts RVA to file offset
- `GetSectionAtVirtualAddress(rva)` - Finds section containing an RVA  
- `GetTableIndexSize(table)` - Determines if metadata table uses 2 or 4-byte indices

Sources: [Mono.Cecil.PE/Image.cs:22-171](), [Mono.Cecil.PE/Image.cs:92-128]()

## Architecture and Platform Support

Mono.Cecil supports multiple target architectures through the `TargetArchitecture` enumeration:

| Architecture | Value | Description |
|--------------|-------|-------------|
| `I386` | 0x014c | 32-bit x86 |
| `AMD64` | 0x8664 | 64-bit x86-64 |
| `IA64` | 0x0200 | Intel Itanium |
| `ARM` | 0x01c0 | ARM 32-bit |
| `ARMv7` | 0x01c4 | ARM v7 |
| `ARM64` | 0xaa64 | ARM 64-bit |

The PE format varies between 32-bit (PE32) and 64-bit (PE32+) architectures, particularly in the optional header structure. Cecil handles this through the `pe64` flag that determines header sizes and field layouts.

Sources: [Mono.Cecil/ModuleKind.cs:28-35](), [Mono.Cecil.PE/ImageWriter.cs:64-65](), [Mono.Cecil.PE/ImageReader.cs:119-120]()

## Section Management

PE files are organized into sections, each serving specific purposes:

```mermaid
graph LR
    subgraph "Section Types"
        TextSec[".text<br/>\"Executable code<br/>Metadata<br/>IL instructions\""]
        RsrcSec[".rsrc<br/>\"Win32 resources<br/>Version info<br/>Manifests\""]
        RelocSec[".reloc<br/>\"Base relocations<br/>Address fixups\""]
    end
    
    subgraph "Section Properties"
        VirtualAddr["VirtualAddress<br/>\"RVA in memory\""]
        FileOffset["PointerToRawData<br/>\"Offset in file\""]
        Size["SizeOfRawData<br/>\"Size on disk\""]
        Characteristics["Characteristics<br/>\"Permissions flags\""]
    end
    
    TextSec --- VirtualAddr
    RsrcSec --- FileOffset  
    RelocSec --- Size
    TextSec --- Characteristics
```

The `.text` section contains the majority of .NET content:
- CLI Header pointing to metadata
- Metadata streams (#~, #Strings, #Blob, etc.)
- IL method bodies
- Import/Export tables for runtime binding

Sources: [Mono.Cecil.PE/ImageReader.cs:237-268](), [Mono.Cecil.PE/ImageWriter.cs:116-149](), [Mono.Cecil.PE/ImageWriter.cs:339-367]()

## Debug Information Integration

PE files can contain debug information through the debug directory:

```mermaid
graph TD
    DebugDir["Debug Directory<br/>\"Array of debug entries\""] 
    
    subgraph "Debug Entry Types"
        CodeView["CodeView<br/>\"PDB path/GUID\""]
        Deterministic["Deterministic<br/>\"Reproducible builds\""]
        EmbeddedPdb["EmbeddedPortablePdb<br/>\"Embedded debug data\""]
        PdbChecksum["PdbChecksum<br/>\"PDB validation\""]
    end
    
    DebugDir --> CodeView
    DebugDir --> Deterministic
    DebugDir --> EmbeddedPdb  
    DebugDir --> PdbChecksum
```

The `ImageDebugHeader` and `ImageDebugHeaderEntry` classes manage debug directory entries, with the writer updating addresses during PE generation.

Sources: [Mono.Cecil.PE/ImageReader.cs:332-371](), [Mono.Cecil.PE/ImageWriter.cs:587-612](), [Test/Mono.Cecil.Tests/ImageReadTests.cs:197-273]()

---

# Page: Import and Resolution

# Import and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil/AssemblyNameReference.cs](Mono.Cecil/AssemblyNameReference.cs)
- [Mono.Cecil/BaseAssemblyResolver.cs](Mono.Cecil/BaseAssemblyResolver.cs)
- [Mono.Cecil/Import.cs](Mono.Cecil/Import.cs)
- [Mono.Cecil/MetadataResolver.cs](Mono.Cecil/MetadataResolver.cs)
- [Mono.Security.Cryptography/CryptoConvert.cs](Mono.Security.Cryptography/CryptoConvert.cs)
- [Mono.Security.Cryptography/CryptoService.cs](Mono.Security.Cryptography/CryptoService.cs)
- [Test/Mono.Cecil.Tests/AssemblyTests.cs](Test/Mono.Cecil.Tests/AssemblyTests.cs)
- [Test/Resources/assemblies/RetargetableExample.dll](Test/Resources/assemblies/RetargetableExample.dll)
- [Test/Resources/assemblies/SQLite-net.dll](Test/Resources/assemblies/SQLite-net.dll)
- [Test/Resources/assemblies/SQLite-net.dll.mdb](Test/Resources/assemblies/SQLite-net.dll.mdb)
- [Test/Resources/assemblies/System.Runtime.dll](Test/Resources/assemblies/System.Runtime.dll)

</details>



The Import and Resolution system in Mono.Cecil handles two critical tasks: resolving references to external metadata definitions and importing metadata from various sources into the Cecil object model. This system enables Cecil to work with assemblies that reference types and members from other assemblies, and to convert between different metadata representations.

This document covers metadata resolution and importing mechanisms. For information about the core assembly processing pipeline, see [Assembly Processing](#2.1). For details about the type system representation, see [Type System](#2.2).

## System Overview

The Import and Resolution system consists of two main subsystems that work together to handle cross-assembly metadata operations:

```mermaid
graph TB
    subgraph "Resolution Subsystem"
        IAssemblyResolver["IAssemblyResolver"]
        IMetadataResolver["IMetadataResolver"] 
        BaseAssemblyResolver["BaseAssemblyResolver"]
        MetadataResolver["MetadataResolver"]
    end
    
    subgraph "Import Subsystem"
        IReflectionImporter["IReflectionImporter"]
        IMetadataImporter["IMetadataImporter"]
        DefaultReflectionImporter["DefaultReflectionImporter"]
        DefaultMetadataImporter["DefaultMetadataImporter"]
    end
    
    subgraph "Core Types"
        AssemblyNameReference["AssemblyNameReference"]
        TypeReference["TypeReference"]
        MethodReference["MethodReference"]
        FieldReference["FieldReference"]
    end
    
    subgraph "External Sources"
        SystemReflection["System.Reflection"]
        ExternalAssemblies["External Assemblies"]
        GAC["Global Assembly Cache"]
    end
    
    IAssemblyResolver --> ExternalAssemblies
    IAssemblyResolver --> GAC
    BaseAssemblyResolver --> IAssemblyResolver
    MetadataResolver --> IAssemblyResolver
    IMetadataResolver --> MetadataResolver
    
    DefaultReflectionImporter --> SystemReflection
    DefaultMetadataImporter --> ExternalAssemblies
    IReflectionImporter --> DefaultReflectionImporter
    IMetadataImporter --> DefaultMetadataImporter
    
    MetadataResolver --> Core Types
    DefaultReflectionImporter --> Core Types
    DefaultMetadataImporter --> Core Types
```

Sources: [Mono.Cecil/Import.cs:20-41](), [Mono.Cecil/MetadataResolver.cs:17-26](), [Mono.Cecil/BaseAssemblyResolver.cs:69]()

## Assembly Resolution

Assembly resolution is the process of locating and loading assembly definitions from assembly name references. The `IAssemblyResolver` interface defines the contract for this functionality.

### Assembly Resolver Architecture

```mermaid
graph TB
    AssemblyNameReference["AssemblyNameReference"] --> IAssemblyResolver["IAssemblyResolver"]
    IAssemblyResolver --> BaseAssemblyResolver["BaseAssemblyResolver"]
    
    subgraph "Resolution Strategy"
        BaseAssemblyResolver --> SearchDirectories["Search Directories"]
        BaseAssemblyResolver --> TrustedPlatformAssemblies["Trusted Platform Assemblies (.NET Core)"]
        BaseAssemblyResolver --> FrameworkDirectories["Framework Directories"]
        BaseAssemblyResolver --> GAC["Global Assembly Cache"]
        BaseAssemblyResolver --> ResolveFailure["ResolveFailure Event"]
    end
    
    subgraph "Platform-Specific"
        TrustedPlatformAssemblies --> NetCore[".NET Core"]
        GAC --> NetFramework[".NET Framework"]
        GAC --> Mono["Mono Runtime"]
    end
    
    SearchDirectories --> AssemblyDefinition["AssemblyDefinition"]
    TrustedPlatformAssemblies --> AssemblyDefinition
    FrameworkDirectories --> AssemblyDefinition
    GAC --> AssemblyDefinition
    ResolveFailure --> AssemblyDefinition
```

Sources: [Mono.Cecil/BaseAssemblyResolver.cs:115-173](), [Mono.Cecil/BaseAssemblyResolver.cs:176-185]()

### Resolution Process

The `BaseAssemblyResolver` implements a multi-stage resolution process:

| Stage | Description | Implementation |
|-------|-------------|----------------|
| 1. Search Directories | Check user-specified directories | [BaseAssemblyResolver.cs:125-127]() |
| 2. Retargetable Handling | Handle retargetable assemblies | [BaseAssemblyResolver.cs:129-134]() |
| 3. Platform Assemblies | Check trusted platform assemblies (.NET Core) | [BaseAssemblyResolver.cs:137-139]() |
| 4. Framework Directories | Search framework installation paths | [BaseAssemblyResolver.cs:141-164]() |
| 5. GAC Resolution | Search Global Assembly Cache | [BaseAssemblyResolver.cs:158-160]() |
| 6. Failure Events | Invoke custom resolution handlers | [BaseAssemblyResolver.cs:166-170]() |

Sources: [Mono.Cecil/BaseAssemblyResolver.cs:120-173]()

## Metadata Resolution

Metadata resolution converts references (`TypeReference`, `MethodReference`, `FieldReference`) into their corresponding definitions. The `MetadataResolver` class handles this process.

### Resolution Flow

```mermaid
flowchart TD
    MemberReference["MemberReference<br/>(TypeReference, MethodReference, FieldReference)"]
    
    MemberReference --> MetadataResolver["MetadataResolver.Resolve()"]
    
    MetadataResolver --> GetScope["Get IMetadataScope"]
    GetScope --> CheckScopeType{"Scope Type?"}
    
    CheckScopeType -->|AssemblyNameReference| ResolveAssembly["IAssemblyResolver.Resolve()"]
    CheckScopeType -->|ModuleDefinition| DirectModule["Use Module Directly"]
    CheckScopeType -->|ModuleReference| FindNetModule["Find Netmodule"]
    
    ResolveAssembly --> GetMainModule["Get MainModule"]
    GetMainModule --> SearchInModule["Search in Module"]
    DirectModule --> SearchInModule
    FindNetModule --> SearchInModule
    
    SearchInModule --> CheckExportedTypes{"Has Exported Types?"}
    CheckExportedTypes -->|Yes| SearchExported["Search Exported Types"]
    CheckExportedTypes -->|No| SearchLocal["Search Local Types"]
    SearchExported --> MemberDefinition["MemberDefinition"]
    SearchLocal --> MemberDefinition
```

Sources: [Mono.Cecil/MetadataResolver.cs:97-132](), [Mono.Cecil/MetadataResolver.cs:134-157]()

### Type Resolution Details

The type resolution process handles various scenarios:

```mermaid
graph LR
    TypeReference["TypeReference"] --> GetElementType["Get Element Type"]
    GetElementType --> CheckNested{"Is Nested?"}
    
    CheckNested -->|Yes| ResolveDeclaringType["Resolve Declaring Type"]
    CheckNested -->|No| SearchByNamespace["Search by Namespace"]
    
    ResolveDeclaringType --> SearchNestedTypes["Search Nested Types"]
    SearchByNamespace --> TypeDefinition["TypeDefinition"]
    SearchNestedTypes --> TypeDefinition
```

Sources: [Mono.Cecil/MetadataResolver.cs:159-169]()

## Import System

The import system creates Cecil metadata objects from external sources, primarily `System.Reflection` objects and other Cecil modules.

### Import Architecture

```mermaid
graph TB
    subgraph "Import Sources"
        SystemReflection["System.Reflection Objects"]
        CecilModule["Other Cecil Modules"]
    end
    
    subgraph "Import Interfaces"
        IReflectionImporter["IReflectionImporter"]
        IMetadataImporter["IMetadataImporter"]
    end
    
    subgraph "Import Implementations"
        DefaultReflectionImporter["DefaultReflectionImporter"]
        DefaultMetadataImporter["DefaultMetadataImporter"]
    end
    
    subgraph "Import Context"
        ImportGenericContext["ImportGenericContext"]
    end
    
    subgraph "Cecil Objects"
        CecilTypes["TypeReference<br/>MethodReference<br/>FieldReference<br/>AssemblyNameReference"]
    end
    
    SystemReflection --> IReflectionImporter
    CecilModule --> IMetadataImporter
    
    IReflectionImporter --> DefaultReflectionImporter
    IMetadataImporter --> DefaultMetadataImporter
    
    DefaultReflectionImporter --> ImportGenericContext
    DefaultMetadataImporter --> ImportGenericContext
    
    DefaultReflectionImporter --> CecilTypes
    DefaultMetadataImporter --> CecilTypes
```

Sources: [Mono.Cecil/Import.cs:31-40](), [Mono.Cecil/Import.cs:125-134](), [Mono.Cecil/Import.cs:493-502]()

### Reflection Import Process

The `DefaultReflectionImporter` converts `System.Reflection` objects to Cecil objects:

```mermaid
flowchart TD
    ReflectionType["System.Reflection.Type"] --> ImportType["ImportType()"]
    
    ImportType --> CheckTypeSpec{"Is Type Specification?"}
    CheckTypeSpec -->|Yes| ImportTypeSpec["ImportTypeSpecification()"]
    CheckTypeSpec -->|No| CreateTypeRef["Create TypeReference"]
    
    ImportTypeSpec --> CheckByRef{"ByRef?"}
    ImportTypeSpec --> CheckPointer{"Pointer?"}
    ImportTypeSpec --> CheckArray{"Array?"}
    ImportTypeSpec --> CheckGeneric{"Generic Instance?"}
    ImportTypeSpec --> CheckGenericParam{"Generic Parameter?"}
    
    CheckByRef -->|Yes| ByReferenceType["ByReferenceType"]
    CheckPointer -->|Yes| PointerType["PointerType"]
    CheckArray -->|Yes| ArrayType["ArrayType"]
    CheckGeneric -->|Yes| GenericInstanceType["GenericInstanceType"]
    CheckGenericParam -->|Yes| GenericParameter["GenericParameter"]
    
    CreateTypeRef --> SetScope["Set IMetadataScope"]
    CreateTypeRef --> SetNamespace["Set Namespace"]
    CreateTypeRef --> HandleNested["Handle Nested Types"]
    CreateTypeRef --> ImportGenericParams["Import Generic Parameters"]
    
    SetScope --> TypeReference["TypeReference"]
    SetNamespace --> TypeReference
    HandleNested --> TypeReference
    ImportGenericParams --> TypeReference
```

Sources: [Mono.Cecil/Import.cs:175-203](), [Mono.Cecil/Import.cs:225-243]()

### Generic Context Handling

The `ImportGenericContext` structure manages generic parameter resolution during import operations:

```mermaid
graph TB
    ImportGenericContext["ImportGenericContext"] --> Stack["Collection&lt;IGenericParameterProvider&gt; stack"]
    
    Stack --> PushProvider["Push(IGenericParameterProvider)"]
    Stack --> PopProvider["Pop()"]
    
    ImportGenericContext --> TypeParameter["TypeParameter(string type, int position)"]
    ImportGenericContext --> MethodParameter["MethodParameter(string method, int position)"]
    
    TypeParameter --> SearchStack["Search Stack for Type"]
    MethodParameter --> SearchStack2["Search Stack for Method"]
    
    SearchStack --> GenericParameter1["GenericParameter"]
    SearchStack2 --> GenericParameter2["GenericParameter"]
```

Sources: [Mono.Cecil/Import.cs:42-123]()

## Error Handling

The system defines specific exceptions for resolution and import failures:

### Exception Hierarchy

```mermaid
graph TB
    Exception["Exception"] --> FileNotFoundException["FileNotFoundException"]
    Exception --> ResolutionException["ResolutionException"]
    
    FileNotFoundException --> AssemblyResolutionException["AssemblyResolutionException"]
    
    ResolutionException --> Member["MemberReference member"]
    ResolutionException --> Scope["IMetadataScope Scope"]
    
    AssemblyResolutionException --> Reference["AssemblyNameReference reference"]
```

Sources: [Mono.Cecil/MetadataResolver.cs:31-79](), [Mono.Cecil/BaseAssemblyResolver.cs:40-67]()

### Error Scenarios

| Exception Type | Trigger | Recovery |
|----------------|---------|----------|
| `AssemblyResolutionException` | Assembly not found by resolver | Custom `ResolveFailure` event handler |
| `ResolutionException` | Type/member definition not found | No automatic recovery |
| `InvalidOperationException` | Generic context errors during import | Fix generic parameter context |
| `NotSupportedException` | Unsupported type specifications | Handle specific type constructs |

Sources: [Mono.Cecil/BaseAssemblyResolver.cs:166-172](), [Mono.Cecil/Import.cs:242](), [Mono.Cecil/Import.cs:671]()

---

# Page: Working with Code

# Working with Code

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Mono.Cecil.Cil/CodeReader.cs](Mono.Cecil.Cil/CodeReader.cs)
- [Mono.Cecil.Cil/CodeWriter.cs](Mono.Cecil.Cil/CodeWriter.cs)
- [Mono.Cecil.Cil/MethodBody.cs](Mono.Cecil.Cil/MethodBody.cs)
- [Mono.Cecil.Metadata/Buffers.cs](Mono.Cecil.Metadata/Buffers.cs)
- [Mono.Cecil.PE/TextMap.cs](Mono.Cecil.PE/TextMap.cs)
- [Mono.Cecil/DefaultAssemblyResolver.cs](Mono.Cecil/DefaultAssemblyResolver.cs)
- [Test/Mono.Cecil.Tests/FieldTests.cs](Test/Mono.Cecil.Tests/FieldTests.cs)
- [Test/Mono.Cecil.Tests/ILProcessorTests.cs](Test/Mono.Cecil.Tests/ILProcessorTests.cs)
- [Test/Resources/assemblies/Issue697.dll](Test/Resources/assemblies/Issue697.dll)
- [Test/Resources/assemblies/Issue697.dll.mdb](Test/Resources/assemblies/Issue697.dll.mdb)
- [Test/Resources/il/FieldRVAAlignment.il](Test/Resources/il/FieldRVAAlignment.il)

</details>



This document covers the manipulation of Common Intermediate Language (CIL) code within .NET assemblies using Mono.Cecil. It explains how to read, analyze, and modify method bodies, IL instructions, local variables, and exception handlers. For detailed information about specific IL instruction manipulation, see [CIL Instructions](#3.1). For type name parsing and conversion, see [Type Parsing](#3.2). For working with metadata attributes, see [Custom Attributes](#3.3).

## Overview

Mono.Cecil provides comprehensive support for working with CIL code through several key components that handle the complete lifecycle from reading bytecode to manipulating instructions to writing modified code back to assemblies.

### Core Code Processing Architecture

```mermaid
flowchart TD
    MethodDefinition["MethodDefinition"] --> MethodBody["MethodBody"]
    MethodBody --> Instructions["Instructions Collection"]
    MethodBody --> Variables["Variables Collection"] 
    MethodBody --> ExceptionHandlers["ExceptionHandlers Collection"]
    
    Instructions --> Instruction1["Instruction"]
    Instructions --> Instruction2["Instruction"]
    Instructions --> InstructionN["..."]
    
    Instruction1 --> OpCode1["OpCode"]
    Instruction1 --> Operand1["Operand"]
    
    CodeReader["CodeReader"] --> MethodBody
    MethodBody --> CodeWriter["CodeWriter"]
    
    MethodBody --> ILProcessor["ILProcessor"]
    ILProcessor --> |"Append, Insert, Replace, Remove"| Instructions
    
    Variables --> VariableDefinition["VariableDefinition"]
    ExceptionHandlers --> ExceptionHandler["ExceptionHandler"]
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:18-133](), [Mono.Cecil.Cil/CodeReader.cs:20-665](), [Mono.Cecil.Cil/CodeWriter.cs:23-653]()

## Method Bodies and Instructions

The `MethodBody` class represents the executable content of a method, containing the IL instructions, local variables, and exception handling information. Each method body provides access to its instruction sequence through the `Instructions` property.

```mermaid
classDiagram
    class MethodBody {
        +Instructions : Collection~Instruction~
        +Variables : Collection~VariableDefinition~
        +ExceptionHandlers : Collection~ExceptionHandler~
        +MaxStackSize : int
        +CodeSize : int
        +InitLocals : bool
        +GetILProcessor() : ILProcessor
    }
    
    class Instruction {
        +OpCode : OpCode
        +Operand : object
        +Offset : int
        +Previous : Instruction
        +Next : Instruction
    }
    
    class VariableDefinition {
        +VariableType : TypeReference
        +Index : int
    }
    
    class ExceptionHandler {
        +HandlerType : ExceptionHandlerType
        +TryStart : Instruction
        +TryEnd : Instruction
        +HandlerStart : Instruction
        +HandlerEnd : Instruction
        +CatchType : TypeReference
    }
    
    MethodBody ||--o{ Instruction
    MethodBody ||--o{ VariableDefinition
    MethodBody ||--o{ ExceptionHandler
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:18-88](), [Mono.Cecil.Cil/MethodBody.cs:212-494]()

### Instruction Collections

Instructions are stored in a specialized collection that maintains bidirectional linking between consecutive instructions and automatically updates debug information when the instruction sequence is modified.

| Property | Type | Purpose |
|----------|------|---------|
| `Instructions` | `Collection<Instruction>` | Sequence of IL instructions |
| `Variables` | `Collection<VariableDefinition>` | Local variable definitions |
| `ExceptionHandlers` | `Collection<ExceptionHandler>` | Exception handling blocks |
| `MaxStackSize` | `int` | Maximum evaluation stack depth |
| `CodeSize` | `int` | Total size of IL code in bytes |
| `InitLocals` | `bool` | Whether to zero-initialize local variables |

Sources: [Mono.Cecil.Cil/MethodBody.cs:55-87]()

## Reading and Writing IL Code

The IL code processing pipeline involves reading bytecode from PE files, creating in-memory instruction representations, and writing modified code back to PE format.

### Code Reading Pipeline

```mermaid
flowchart LR
    PEFile["PE File Bytecode"] --> CodeReader["CodeReader"]
    CodeReader --> ReadOpCode["ReadOpCode()"]
    CodeReader --> ReadOperand["ReadOperand()"]
    ReadOpCode --> Instruction["Instruction Objects"]
    ReadOperand --> Instruction
    Instruction --> ResolveBranches["ResolveBranches()"]
    ResolveBranches --> MethodBody["MethodBody"]
    
    CodeReader --> ReadSection["ReadSection()"]
    ReadSection --> ExceptionHandlers["Exception Handlers"]
    ExceptionHandlers --> MethodBody
```

Sources: [Mono.Cecil.Cil/CodeReader.cs:141-164](), [Mono.Cecil.Cil/CodeReader.cs:166-221](), [Mono.Cecil.Cil/CodeReader.cs:298-369]()

### Code Writing Pipeline

```mermaid
flowchart LR
    MethodBody["MethodBody"] --> CodeWriter["CodeWriter"]
    CodeWriter --> ComputeHeader["ComputeHeader()"]
    ComputeHeader --> WriteInstructions["WriteInstructions()"]
    WriteInstructions --> WriteOpCode["WriteOpCode()"]
    WriteInstructions --> WriteOperand["WriteOperand()"]
    WriteOpCode --> PEBytecode["PE File Bytecode"]
    WriteOperand --> PEBytecode
    
    MethodBody --> WriteExceptionHandlers["WriteExceptionHandlers()"]
    WriteExceptionHandlers --> PEBytecode
```

Sources: [Mono.Cecil.Cil/CodeWriter.cs:101-138](), [Mono.Cecil.Cil/CodeWriter.cs:171-182](), [Mono.Cecil.Cil/CodeWriter.cs:509-610]()

The `CodeReader` class handles the parsing of IL bytecode from PE files, while `CodeWriter` handles the reverse process of encoding modified instructions back to bytecode format. Both classes handle opcode encoding, operand parsing, and branch target resolution.

## IL Manipulation with ILProcessor

The `ILProcessor` class provides the primary interface for modifying IL instruction sequences. It maintains instruction linking and automatically updates debug information when instructions are added, removed, or replaced.

### ILProcessor Operations

| Method | Purpose | Example Use Case |
|--------|---------|------------------|
| `Append(instruction)` | Add instruction at end | Adding return statements |
| `InsertBefore(target, instruction)` | Insert before target | Adding logging calls |
| `InsertAfter(target, instruction)` | Insert after target | Adding cleanup code |
| `Replace(target, instruction)` | Replace existing instruction | Changing method calls |
| `Remove(instruction)` | Remove instruction | Dead code elimination |
| `Create(opcode, operand)` | Create new instruction | Building new IL sequences |

Sources: [Test/Mono.Cecil.Tests/ILProcessorTests.cs:16-25](), [Test/Mono.Cecil.Tests/ILProcessorTests.cs:28-40](), [Test/Mono.Cecil.Tests/ILProcessorTests.cs:104-116]()

### Debug Information Updates

When instructions are modified, the instruction collection automatically updates various types of debug information including sequence points, local variable scopes, and async method debug information.

```mermaid
flowchart TD
    InstructionEdit["Instruction Modification"] --> UpdateDebugInfo["UpdateDebugInformation()"]
    UpdateDebugInfo --> UpdateLocalScope["UpdateLocalScope()"]
    UpdateDebugInfo --> UpdateStateMachineScope["UpdateStateMachineScope()"]  
    UpdateDebugInfo --> UpdateAsyncMethodBody["UpdateAsyncMethodBody()"]
    
    UpdateLocalScope --> SequencePoints["Sequence Points"]
    UpdateLocalScope --> VariableScopes["Variable Scopes"]
    UpdateStateMachineScope --> StateMachineDebugInfo["State Machine Debug Info"]
    UpdateAsyncMethodBody --> AsyncDebugInfo["Async Debug Info"]
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:309-395](), [Mono.Cecil.Cil/MethodBody.cs:355-368](), [Mono.Cecil.Cil/MethodBody.cs:370-395]()

## Working with Local Variables

Local variables in method bodies are represented by `VariableDefinition` objects that specify the variable type and index. The variables collection maintains index consistency when variables are added or removed.

### Variable Index Management

The `VariableDefinitionCollection` automatically manages variable indices and updates debug information when the variable collection is modified:

```mermaid
flowchart TD
    AddVariable["Add Variable"] --> UpdateIndices["UpdateVariableIndices()"]
    RemoveVariable["Remove Variable"] --> UpdateIndices
    UpdateIndices --> UpdateDebugScopes["Update Debug Variable Scopes"]
    UpdateIndices --> ResolveVariableRefs["Resolve Variable References"]
    
    UpdateDebugScopes --> VariableDebugInfo["VariableDebugInformation"]
    ResolveVariableRefs --> InstructionOperands["Instruction Operands"]
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:172-209](), [Mono.Cecil.Cil/MethodBody.cs:150-170]()

## Exception Handler Processing

Exception handlers define protected regions and their corresponding handler blocks. The system supports different handler types including catch blocks, finally blocks, and filter blocks.

### Exception Handler Structure

Exception handlers are read from PE metadata sections and maintain references to specific instructions that mark the boundaries of try and handler blocks:

```mermaid
graph LR
    TryStart["Try Start"] --> TryEnd["Try End"]
    HandlerStart["Handler Start"] --> HandlerEnd["Handler End"]
    
    TryStart -.-> CatchType["Catch Type"]
    TryStart -.-> FilterStart["Filter Start"]
    
    subgraph "Exception Handler"
        HandlerType["Handler Type"]
        TryStart
        TryEnd
        HandlerStart  
        HandlerEnd
        CatchType
        FilterStart
    end
```

Sources: [Mono.Cecil.Cil/CodeReader.cs:338-369](), [Mono.Cecil.Cil/CodeWriter.cs:580-610]()

The exception handler reading and writing process handles both small and fat section formats depending on the offset ranges and number of handlers in the method.

---

# Page: CIL Instructions

# CIL Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Mono.Cecil.Cil/CodeReader.cs](Mono.Cecil.Cil/CodeReader.cs)
- [Mono.Cecil.Cil/CodeWriter.cs](Mono.Cecil.Cil/CodeWriter.cs)
- [Mono.Cecil.Cil/MethodBody.cs](Mono.Cecil.Cil/MethodBody.cs)
- [Mono.Cecil.Metadata/Buffers.cs](Mono.Cecil.Metadata/Buffers.cs)
- [Mono.Cecil.PE/TextMap.cs](Mono.Cecil.PE/TextMap.cs)
- [Mono.Cecil/DefaultAssemblyResolver.cs](Mono.Cecil/DefaultAssemblyResolver.cs)
- [Test/Mono.Cecil.Tests/FieldTests.cs](Test/Mono.Cecil.Tests/FieldTests.cs)
- [Test/Mono.Cecil.Tests/ILProcessorTests.cs](Test/Mono.Cecil.Tests/ILProcessorTests.cs)
- [Test/Resources/assemblies/Issue697.dll](Test/Resources/assemblies/Issue697.dll)
- [Test/Resources/assemblies/Issue697.dll.mdb](Test/Resources/assemblies/Issue697.dll.mdb)
- [Test/Resources/il/FieldRVAAlignment.il](Test/Resources/il/FieldRVAAlignment.il)

</details>



This page covers the representation, reading, writing, and manipulation of Common Intermediate Language (CIL) instructions in Mono.Cecil. It explains how method bodies are structured, how IL bytecode is parsed into instruction objects, and how to programmatically modify method implementations.

For information about the broader type system and metadata representation, see [Type System](#2.2). For details about debug symbol integration, see [Debug Information](#4).

## Core Architecture

The CIL instruction system in Mono.Cecil is built around several key classes that work together to represent and manipulate method implementations.

### Method Body Structure

The `MethodBody` class serves as the central container for all elements of a method's implementation, including the instruction sequence, local variables, and exception handlers.

```mermaid
classDiagram
    direction TB
    
    class MethodBody {
        +MethodDefinition method
        +Collection~Instruction~ Instructions
        +Collection~VariableDefinition~ Variables  
        +Collection~ExceptionHandler~ ExceptionHandlers
        +int MaxStackSize
        +int CodeSize
        +bool InitLocals
        +MetadataToken LocalVarToken
        +ILProcessor GetILProcessor()
    }
    
    class Instruction {
        +int Offset
        +OpCode OpCode
        +object Operand
        +Instruction Previous
        +Instruction Next
        +int GetSize()
    }
    
    class VariableDefinition {
        +int Index
        +TypeReference VariableType
        +string Name
    }
    
    class ExceptionHandler {
        +ExceptionHandlerType HandlerType
        +Instruction TryStart
        +Instruction TryEnd
        +Instruction HandlerStart
        +Instruction HandlerEnd
        +TypeReference CatchType
        +Instruction FilterStart
    }
    
    class InstructionCollection {
        +MethodDefinition method
        +OnAdd(Instruction, int)
        +OnInsert(Instruction, int)
        +OnRemove(Instruction, int)
    }
    
    class VariableDefinitionCollection {
        +MethodDefinition method
        +OnAdd(VariableDefinition, int)
        +UpdateVariableIndices()
    }
    
    MethodBody *-- InstructionCollection
    MethodBody *-- VariableDefinitionCollection
    MethodBody *-- "0..*" ExceptionHandler
    InstructionCollection *-- "0..*" Instruction
    VariableDefinitionCollection *-- "0..*" VariableDefinition
    Instruction --> Instruction : "Previous/Next"
```

**Core Method Body Pipeline**

```mermaid
flowchart LR
    A["PE Bytecode"] --> B["CodeReader"]
    B --> C["MethodBody"]
    C --> D["Instructions"]
    C --> E["Variables"] 
    C --> F["ExceptionHandlers"]
    
    C --> G["ILProcessor"]
    G --> H["Modify Instructions"]
    H --> I["CodeWriter"]
    I --> J["PE Bytecode"]
    
    style C fill:#f9f9f9
    style G fill:#f9f9f9
```

Sources: [Mono.Cecil.Cil/MethodBody.cs:18-133](), [Mono.Cecil.Cil/MethodBody.cs:212-494]()

## Reading CIL Instructions

The `CodeReader` class handles the conversion from raw PE bytecode to structured `Instruction` objects. This process involves parsing opcodes, operands, and resolving branch targets.

### Bytecode Parsing Process

```mermaid
flowchart TD
    A["Raw Method Bytes"] --> B["ReadMethodBody()"]
    B --> C{"Header Type?"}
    C -->|"Tiny (0x2)"| D["Read Tiny Header"]
    C -->|"Fat (0x3)"| E["Read Fat Header"]
    
    D --> F["Extract Code Size"]
    E --> G["Extract Code Size, Stack Size, Variables"]
    
    F --> H["ReadCode()"]
    G --> H
    
    H --> I["Parse OpCode Bytes"]
    I --> J["ReadOperand()"]
    J --> K["Create Instruction"]
    K --> L["Add to Instructions"]
    L --> M{"More Bytes?"}
    M -->|"Yes"| I
    M -->|"No"| N["ResolveBranches()"]
    
    N --> O["MethodBody with Instructions"]
    
    style H fill:#f9f9f9
    style N fill:#f9f9f9
```

The reader handles various operand types including immediate values, metadata tokens, branch targets, and variable/parameter references:

- **Immediate Values**: `InlineI`, `InlineI8`, `InlineR`, `ShortInlineI`
- **Metadata References**: `InlineType`, `InlineMethod`, `InlineField`, `InlineTok`
- **Branch Targets**: `InlineBrTarget`, `ShortInlineBrTarget`, `InlineSwitch`
- **Local Access**: `InlineVar`, `ShortInlineVar`, `InlineArg`, `ShortInlineArg`

Sources: [Mono.Cecil.Cil/CodeReader.cs:54-164](), [Mono.Cecil.Cil/CodeReader.cs:174-221](), [Mono.Cecil.Cil/CodeReader.cs:243-296]()

## Writing CIL Instructions

The `CodeWriter` class performs the reverse operation, converting `Instruction` objects back into PE-compliant bytecode. This involves computing offsets, encoding operands, and generating the appropriate method header format.

### Instruction Encoding Pipeline

```mermaid
flowchart TD
    A["MethodBody"] --> B["ComputeHeader()"]
    B --> C["Calculate Offsets"]
    C --> D["Compute Stack Sizes"]
    D --> E{"Requires Fat Header?"}
    
    E -->|"Yes"| F["WriteFatHeader()"]
    E -->|"No"| G["Write Tiny Header"]
    
    F --> H["WriteInstructions()"]
    G --> H
    
    H --> I["WriteOpCode()"]
    I --> J["WriteOperand()"]
    J --> K{"More Instructions?"}
    K -->|"Yes"| I
    K -->|"No"| L["WriteExceptionHandlers()"]
    
    L --> M["Complete Bytecode"]
    
    style B fill:#f9f9f9
    style H fill:#f9f9f9
    style L fill:#f9f9f9
```

The writer automatically determines the optimal header format based on method characteristics:

- **Tiny Header**: Code size < 64 bytes, no variables, no exception handlers, stack size ≤ 8
- **Fat Header**: Larger methods or those requiring local variables and exception handling

Sources: [Mono.Cecil.Cil/CodeWriter.cs:101-138](), [Mono.Cecil.Cil/CodeWriter.cs:171-181](), [Mono.Cecil.Cil/CodeWriter.cs:322-345]()

## Instruction Manipulation

The `ILProcessor` provides high-level operations for modifying method bodies without manually managing instruction relationships and debug information.

### ILProcessor Operations

```mermaid
flowchart LR
    A["ILProcessor"] --> B["Create()"]
    A --> C["Append()"] 
    A --> D["InsertBefore()"]
    A --> E["InsertAfter()"]
    A --> F["Replace()"]
    A --> G["Remove()"]
    
    B --> H["New Instruction"]
    C --> I["Add to End"]
    D --> J["Insert at Position"]
    E --> J
    F --> K["Replace Existing"]
    G --> L["Remove Instruction"]
    
    I --> M["Update Links"]
    J --> M
    K --> M
    L --> M
    
    M --> N["Update Debug Info"]
    N --> O["Modified MethodBody"]
    
    style A fill:#f9f9f9
    style M fill:#f9f9f9
    style N fill:#f9f9f9
```

### Instruction Collection Management

The `InstructionCollection` automatically maintains instruction linking and debug information when instructions are modified:

- **Linked List Structure**: Instructions maintain `Previous` and `Next` references
- **Offset Management**: Instruction offsets are computed during writing
- **Debug Info Updates**: Sequence points and scope boundaries are adjusted automatically

Sources: [Test/Mono.Cecil.Tests/ILProcessorTests.cs:16-41](), [Test/Mono.Cecil.Tests/ILProcessorTests.cs:104-130](), [Mono.Cecil.Cil/MethodBody.cs:227-292]()

## Debug Information Handling

When instructions are modified, the system automatically updates associated debug information including sequence points, local variable scopes, and state machine information.

### Debug Information Update Process

```mermaid
flowchart TD
    A["Instruction Modification"] --> B["UpdateDebugInformation()"]
    B --> C["InstructionOffsetResolver"]
    
    C --> D["Resolve Sequence Points"]
    C --> E["Update Local Scopes"]
    C --> F["Update State Machine Scopes"]
    C --> G["Update Async Method Info"]
    
    D --> H["Maintain Source Mapping"]
    E --> I["Adjust Variable Scopes"]
    F --> J["Update Async State Boundaries"]
    G --> K["Update Yield/Resume Points"]
    
    H --> L["Consistent Debug Info"]
    I --> L
    J --> L
    K --> L
    
    style C fill:#f9f9f9
    style L fill:#f9f9f9
```

The system uses an `InstructionOffsetResolver` to efficiently convert between numeric offsets and instruction references, minimizing the performance impact of debug information updates.

Sources: [Mono.Cecil.Cil/MethodBody.cs:309-395](), [Mono.Cecil.Cil/MethodBody.cs:397-493](), [Test/Mono.Cecil.Tests/ILProcessorTests.cs:162-181]()

## Exception Handling

Exception handlers are represented as separate objects that reference specific instructions within the method body for try/catch/finally boundaries.

### Exception Handler Structure

```mermaid
classDiagram
    direction TB
    
    class ExceptionHandler {
        +ExceptionHandlerType HandlerType
        +Instruction TryStart
        +Instruction TryEnd  
        +Instruction HandlerStart
        +Instruction HandlerEnd
        +TypeReference CatchType
        +Instruction FilterStart
    }
    
    class ExceptionHandlerType {
        <<enumeration>>
        Catch
        Filter
        Finally
        Fault
    }
    
    class Instruction {
        +int Offset
        +OpCode OpCode
        +object Operand
    }
    
    ExceptionHandler --> ExceptionHandlerType
    ExceptionHandler --> Instruction : "TryStart/TryEnd"
    ExceptionHandler --> Instruction : "HandlerStart/HandlerEnd"
    ExceptionHandler --> Instruction : "FilterStart"
```

Exception handlers are read from the method's exception table section and written back during code generation, with automatic handling of small vs. fat exception table formats based on offset ranges.

Sources: [Mono.Cecil.Cil/CodeReader.cs:298-369](), [Mono.Cecil.Cil/CodeWriter.cs:509-610]()

---

# Page: Type Parsing

# Type Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil/TypeParser.cs](Mono.Cecil/TypeParser.cs)
- [Mono/Empty.cs](Mono/Empty.cs)
- [Test/Mono.Cecil.Tests/TypeParserTests.cs](Test/Mono.Cecil.Tests/TypeParserTests.cs)
- [Test/Resources/assemblies/ManagedWinmd.winmd](Test/Resources/assemblies/ManagedWinmd.winmd)

</details>



Type parsing in Mono.Cecil provides functionality to convert between string representations of .NET types and `TypeReference` objects. This system allows developers to work with type names in their textual form (as they appear in source code or documentation) and convert them into the Cecil object model for manipulation and analysis.

For information about the broader type system representation, see [Type System](#2.2). For working with CIL instructions that reference types, see [CIL Instructions](#3.1).

## Purpose and Architecture

The type parser serves as a bidirectional converter between human-readable type name strings and Cecil's `TypeReference` objects. It handles the full complexity of .NET type naming conventions, including generics, arrays, nested types, and assembly-qualified names.

**Type Parsing Flow**
```mermaid
flowchart TD
    A["String Type Name"] --> B["TypeParser.ParseType()"]
    B --> C["Internal Type Object"]
    C --> D["GetTypeReference()"]
    D --> E["TypeReference"]
    
    E --> F["TypeParser.ToParseable()"]
    F --> G["String Type Name"]
    
    H["ModuleDefinition"] --> B
    I["Assembly Resolution"] --> D
    
    subgraph "Parser Components"
        J["ParsePart()"]
        K["ParseGenericArguments()"]
        L["ParseSpecs()"]
        M["ParseAssemblyName()"]
    end
    
    C --> J
    C --> K
    C --> L
    C --> M
```

Sources: [Mono.Cecil/TypeParser.cs:237-244](), [Mono.Cecil/TypeParser.cs:405-413]()

## String to TypeReference Conversion

The primary entry point for parsing type names is `TypeParser.ParseType()`, which accepts a module context and a type name string.

**Parsing Process**
```mermaid
flowchart TD
    A["Input String"] --> B["TypeParser Constructor"]
    B --> C["ParseType(bool fq_name)"]
    
    C --> D["ParsePart()"]
    C --> E["ParseNestedNames()"]
    C --> F["TryGetArity()"]
    C --> G["ParseGenericArguments()"]
    C --> H["ParseSpecs()"]
    C --> I["ParseAssemblyName()"]
    
    J["Internal Type"] --> K["GetTypeReference()"]
    K --> L["TryGetDefinition()"]
    K --> M["CreateReference()"]
    K --> N["CreateSpecs()"]
    
    N --> O["Final TypeReference"]
    
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

The parser handles these components in sequence:
- **Type name**: Base type identifier [Mono.Cecil/TypeParser.cs:102-113]()
- **Nested types**: Plus-separated nested type names [Mono.Cecil/TypeParser.cs:126-133]()
- **Generic arity**: Backtick notation for generic parameter count [Mono.Cecil/TypeParser.cs:62-76]()
- **Generic arguments**: Bracketed type argument lists [Mono.Cecil/TypeParser.cs:194-216]()
- **Type specifications**: Pointers, references, arrays [Mono.Cecil/TypeParser.cs:150-192]()
- **Assembly qualification**: Assembly name after comma [Mono.Cecil/TypeParser.cs:218-235]()

Sources: [Mono.Cecil/TypeParser.cs:44-60](), [Mono.Cecil/TypeParser.cs:237-244]()

## Supported Type Formats

The type parser supports the complete range of .NET type name formats:

| Format Category | Example | Description |
|-----------------|---------|-------------|
| Simple Types | `System.String` | Basic type names with namespace |
| Generic Types | `Dictionary\`2` | Open generic types with arity |
| Generic Instances | `Dictionary\`2[System.String,System.Int32]` | Closed generic types with arguments |
| Nested Types | `OuterClass+InnerClass` | Types nested within other types |
| Arrays | `System.String[]` | Single-dimensional arrays |
| Multi-dimensional | `System.String[,,]` | Multi-dimensional arrays |
| Pointers | `System.Int32*` | Unmanaged pointers |
| References | `System.String&` | By-reference parameters |
| Assembly-Qualified | `System.String, mscorlib` | Types with assembly information |

**Type Specification Parsing**
```mermaid
flowchart TD
    A["ParseSpecs()"] --> B{"Character?"}
    
    B -->|"*"| C["Add Ptr Spec"]
    B -->|"&"| D["Add ByRef Spec"] 
    B -->|"["| E{"Next Character?"}
    
    E -->|"]"| F["Add SzArray Spec"]
    E -->|"*"| G["Add Rank 1 Spec"]
    E -->|","| H["Count Commas"]
    
    H --> I["Add Multi-dim Spec"]
    
    C --> J["Continue Parsing"]
    D --> J
    F --> J
    G --> J
    I --> J
    
    J --> B
    J --> K["Return Specs Array"]
```

Sources: [Mono.Cecil/TypeParser.cs:150-192](), [Test/Mono.Cecil.Tests/TypeParserTests.cs:66-85]()

## TypeReference to String Conversion

The `ToParseable()` method converts `TypeReference` objects back to parseable string format, preserving all type information needed for round-trip conversion.

**Serialization Components**
```mermaid
flowchart TD
    A["TypeReference"] --> B["ToParseable()"]
    B --> C["AppendType()"]
    
    C --> D["Handle Declaring Type"]
    C --> E["Append Namespace"]  
    C --> F["Append Name"]
    C --> G["AppendTypeSpecification()"]
    C --> H["Append Assembly Info"]
    
    subgraph "Type Specifications"
        I["Pointer: *"]
        J["ByReference: &"]
        K["SzArray: []"]
        L["Array: [,,,]"]
        M["Generic Instance: [args]"]
    end
    
    G --> I
    G --> J
    G --> K
    G --> L
    G --> M
    
    D --> N["Final String"]
    E --> N
    F --> N
    G --> N
    H --> N
```

The serializer handles special characters by escaping them with backslashes when they appear in type or namespace names [Mono.Cecil/TypeParser.cs:415-423]().

Sources: [Mono.Cecil/TypeParser.cs:405-413](), [Mono.Cecil/TypeParser.cs:425-453]()

## Parser Implementation Details

The parser uses a character-by-character state machine approach to handle the complex grammar of .NET type names.

**Key Parser Methods**

| Method | Purpose | Handles |
|--------|---------|---------|
| `ParsePart()` | Parse type name segment | Escaping, delimiters |
| `ParseNestedNames()` | Parse nested type chain | Plus-separated names |
| `ParseGenericArguments()` | Parse generic type arguments | Bracketed argument lists |
| `ParseSpecs()` | Parse type specifications | Arrays, pointers, references |
| `TryGetArity()` | Extract generic arity | Backtick notation |

The parser maintains position state and uses helper methods for common operations like delimiter detection [Mono.Cecil/TypeParser.cs:115-118]() and whitespace handling [Mono.Cecil/TypeParser.cs:120-124]().

**Type Resolution Process**
```mermaid
flowchart TD
    A["Parsed Type Info"] --> B["GetTypeReference()"]
    B --> C["TryGetDefinition()"]
    
    C -->|"Found"| D["Return TypeDefinition"]
    C -->|"Not Found"| E["CreateReference()"]
    
    E --> F["SplitFullName()"]
    F --> G["Create TypeReference"]
    G --> H["Process Primitive Types"]
    H --> I["Add Generic Parameters"]
    
    I --> J["Handle Nested Types"]
    J --> K["CreateSpecs()"]
    K --> L["Apply Type Specifications"]
    
    L --> M["Final TypeReference"]
    D --> K
```

The resolution process first attempts to find existing type definitions within the current module before creating new type references [Mono.Cecil/TypeParser.cs:369-392]().

Sources: [Mono.Cecil/TypeParser.cs:246-257](), [Mono.Cecil/TypeParser.cs:321-344](), [Mono.Cecil/TypeParser.cs:259-291]()

---

# Page: Custom Attributes

# Custom Attributes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil/CustomAttribute.cs](Mono.Cecil/CustomAttribute.cs)
- [Mono.Cecil/ICustomAttributeProvider.cs](Mono.Cecil/ICustomAttributeProvider.cs)
- [Mono.Cecil/IGenericParameterProvider.cs](Mono.Cecil/IGenericParameterProvider.cs)
- [Mono.Cecil/IMarshalInfoProvider.cs](Mono.Cecil/IMarshalInfoProvider.cs)
- [Mono.Cecil/SecurityDeclaration.cs](Mono.Cecil/SecurityDeclaration.cs)
- [Test/Mono.Cecil.Tests/CompilationService.cs](Test/Mono.Cecil.Tests/CompilationService.cs)
- [Test/Mono.Cecil.Tests/CustomAttributesTests.cs](Test/Mono.Cecil.Tests/CustomAttributesTests.cs)
- [Test/Resources/assemblies/GenericAttributes.dll](Test/Resources/assemblies/GenericAttributes.dll)
- [Test/Resources/assemblies/GenericParameterConstraintAttributes.dll](Test/Resources/assemblies/GenericParameterConstraintAttributes.dll)
- [Test/Resources/cs/CustomAttributes.cs](Test/Resources/cs/CustomAttributes.cs)
- [Test/Resources/il/ca-empty-blob.il](Test/Resources/il/ca-empty-blob.il)
- [Test/Resources/il/types.il](Test/Resources/il/types.il)

</details>



This document covers the custom attribute system in Mono.Cecil, which enables reading, creating, and manipulating .NET custom attributes attached to metadata elements like types, methods, fields, and assemblies. Custom attributes store additional metadata that can be queried at runtime or during static analysis.

For information about security attributes, see Security Declarations. For general metadata manipulation, see [Core Architecture](#2).

## Core Components

The custom attribute system consists of several key classes that work together to represent and manipulate attribute metadata:

```mermaid
classDiagram
    direction TB
    
    class ICustomAttributeProvider {
        <<interface>>
        +Collection~CustomAttribute~ CustomAttributes
        +bool HasCustomAttributes
    }
    
    class CustomAttribute {
        +MethodReference Constructor
        +TypeReference AttributeType
        +bool IsResolved
        +Collection~CustomAttributeArgument~ ConstructorArguments
        +Collection~CustomAttributeNamedArgument~ Fields
        +Collection~CustomAttributeNamedArgument~ Properties
        +GetBlob() byte[]
        +Resolve() void
    }
    
    class CustomAttributeArgument {
        +TypeReference Type
        +object Value
        +CustomAttributeArgument(TypeReference, object)
    }
    
    class CustomAttributeNamedArgument {
        +string Name
        +CustomAttributeArgument Argument
        +CustomAttributeNamedArgument(string, CustomAttributeArgument)
    }
    
    class ICustomAttribute {
        <<interface>>
        +TypeReference AttributeType
        +bool HasFields
        +bool HasProperties
        +bool HasConstructorArguments
        +Collection~CustomAttributeNamedArgument~ Fields
        +Collection~CustomAttributeNamedArgument~ Properties
        +Collection~CustomAttributeArgument~ ConstructorArguments
    }
    
    ICustomAttributeProvider ||--o{ CustomAttribute : "provides"
    CustomAttribute ..|> ICustomAttribute
    CustomAttribute *-- CustomAttributeArgument : "constructor args"
    CustomAttribute *-- CustomAttributeNamedArgument : "fields/properties"
    CustomAttributeNamedArgument *-- CustomAttributeArgument : "contains"
```

**Sources:** [Mono.Cecil/CustomAttribute.cs:1-220](), [Mono.Cecil/ICustomAttributeProvider.cs:1-46]()

## Attribute Structure and Arguments

Custom attributes consist of three main parts: the attribute type, constructor arguments, and named arguments (fields and properties). The structure mirrors how attributes are declared in .NET languages:

```mermaid
graph TD
    CustomAttribute["CustomAttribute"] --> Constructor["MethodReference Constructor"]
    CustomAttribute --> ConstructorArgs["Collection<CustomAttributeArgument>"]
    CustomAttribute --> Fields["Collection<CustomAttributeNamedArgument>"]
    CustomAttribute --> Properties["Collection<CustomAttributeNamedArgument>"]
    
    ConstructorArgs --> CtorArg1["CustomAttributeArgument"]
    ConstructorArgs --> CtorArg2["CustomAttributeArgument"]
    
    Fields --> Field1["CustomAttributeNamedArgument"]
    Properties --> Prop1["CustomAttributeNamedArgument"]
    
    CtorArg1 --> ArgType1["TypeReference Type"]
    CtorArg1 --> ArgValue1["object Value"]
    
    Field1 --> FieldName["string Name"]
    Field1 --> FieldArg["CustomAttributeArgument"]
```

### Argument Types

Custom attribute arguments support various data types including:

- **Primitives**: `sbyte`, `byte`, `bool`, `char`, `short`, `ushort`, `int`, `uint`, `long`, `ulong`, `float`, `double`
- **Strings**: Including null strings and strings with embedded null characters
- **Enums**: Both resolved and unresolved enum types
- **Types**: Represented as `TypeReference` objects
- **Arrays**: Including nested arrays and arrays of complex types
- **Boxed objects**: Primitive values boxed as `object`

**Sources:** [Mono.Cecil/CustomAttribute.cs:18-58](), [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:52-86]()

## Reading Custom Attributes

Custom attributes are accessed through the `ICustomAttributeProvider` interface, which is implemented by most metadata elements:

### Checking for Attributes

```csharp
// Check if a type has custom attributes
if (typeDefinition.HasCustomAttributes)
{
    // Access the attributes collection
    var attributes = typeDefinition.CustomAttributes;
}
```

### Lazy Resolution

Custom attributes use lazy loading to improve performance. When reading from an assembly, attributes are not fully parsed until accessed:

```mermaid
sequenceDiagram
    participant Client
    participant CustomAttribute
    participant ModuleDefinition
    participant MetadataReader
    
    Client->>CustomAttribute: Access ConstructorArguments
    CustomAttribute->>CustomAttribute: Check if resolved
    alt Not resolved
        CustomAttribute->>ModuleDefinition: Read attribute data
        ModuleDefinition->>MetadataReader: ReadCustomAttributeSignature
        MetadataReader-->>CustomAttribute: Parse arguments
        CustomAttribute->>CustomAttribute: Set resolved = true
    end
    CustomAttribute-->>Client: Return arguments
```

**Sources:** [Mono.Cecil/CustomAttribute.cs:193-218](), [Mono.Cecil/ICustomAttributeProvider.cs:24-44]()

## Creating Custom Attributes

Custom attributes can be created programmatically in several ways:

### From Constructor Reference

```csharp
// Create attribute with constructor reference
var constructor = module.ImportReference(typeof(ObsoleteAttribute).GetConstructor(new[] { typeof(string) }));
var attribute = new CustomAttribute(constructor);

// Add constructor arguments
attribute.ConstructorArguments.Add(new CustomAttributeArgument(module.TypeSystem.String, "This is obsolete"));
```

### From Raw Blob Data

```csharp
// Create from pre-built attribute blob
var constructor = module.ImportReference(typeof(AssemblyTitleAttribute).GetConstructor(new[] { typeof(string) }));
var blob = BuildAttributeBlob(); // Custom method to build blob
var attribute = new CustomAttribute(constructor, blob);
```

**Sources:** [Mono.Cecil/CustomAttribute.cs:169-180](), [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:586-621]()

## Supported Data Types and Examples

The custom attribute system supports complex data types as demonstrated in the test suite:

### Primitive Types

```csharp
// Various primitive types in constructor arguments
[Foo(-12, 242, true, false, 4242, -1983, 'c')]
```

### Arrays

```csharp
// Character arrays
[Foo(new char[] { 'c', 'e', 'c', 'i', 'l' })]

// Object arrays with mixed types
[Foo(new object[] { "2", 2, 'c' })]
```

### Enum Types

```csharp
// Enum values (both resolved and type references)
[Foo(Bingo.Fuel)]
[Foo(System.Security.AccessControl.AceFlags.NoPropagateInherit)]
```

### Type References

```csharp
// Type arguments including generics
[Foo(typeof(Dictionary<,>))]              // Open generic
[Foo(typeof(Dictionary<string, int>))]     // Closed generic
```

### Named Arguments

```csharp
// Field and property assignments
[Foo(Bang = 42, Pan = new object[] { 1, "2", '3' }, Fiou = null)]
```

**Sources:** [Test/Resources/cs/CustomAttributes.cs:1-199](), [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:102-425]()

## Resolution and Metadata Integration

Custom attributes integrate with the broader metadata system through several mechanisms:

### Metadata Token Integration

```mermaid
graph LR
    CustomAttribute["CustomAttribute"] --> MetadataToken["uint signature"]
    MetadataToken --> CustomAttributeTable["CustomAttribute Table"]
    CustomAttributeTable --> AttributeType["TypeDef/TypeRef"]
    CustomAttributeTable --> Parent["Parent Token"]
    CustomAttributeTable --> Value["Blob Index"]
```

### Module Integration

Custom attributes maintain references to their containing module for resolution:

- **HasImage**: Indicates if the attribute can be resolved from metadata
- **Module**: Provides access to the containing `ModuleDefinition`
- **SyncRoot**: Ensures thread-safe resolution in concurrent scenarios

**Sources:** [Mono.Cecil/CustomAttribute.cs:154-161](), [Mono.Cecil/CustomAttribute.cs:193-218]()

## Generic Attributes

The system supports generic attributes with proper type resolution:

```csharp
// Generic attribute with string type parameter
[GenericAttribute<string>("t", F = "f", P = "p")]

// Generic attribute with enum defined in generic type
[Foo(GenericWithEnum<Bingo>.OnGenericNumber.Two)]
```

These require special handling for type resolution and argument parsing, particularly for nested generic types and generic enum types.

**Sources:** [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:468-719](), [Test/Resources/assemblies/GenericAttributes.dll:1-27]()

---

# Page: Debug Information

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

# Page: Debug Symbol Architecture

# Debug Symbol Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.Cil/Symbols.cs](Mono.Cecil.Cil/Symbols.cs)
- [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs](symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs)
- [symbols/pdb/Mono.Cecil.Pdb/NativePdbWriter.cs](symbols/pdb/Mono.Cecil.Pdb/NativePdbWriter.cs)
- [symbols/pdb/Test/Mono.Cecil.Tests/PdbTests.cs](symbols/pdb/Test/Mono.Cecil.Tests/PdbTests.cs)

</details>



This document explains the general debug symbol system architecture in Mono.Cecil, including the core interfaces, debug information model, and how different symbol formats are supported through a pluggable provider system. For specific details about Portable PDB support, see [Portable PDB](#4.2). For native PDB and MDB format details, see [Native Symbol Formats](#4.3).

## Core Architecture Overview

Mono.Cecil's debug symbol architecture uses a pluggable provider system that can handle multiple debug symbol formats through a common interface. The system separates the debug information model from the specific format implementations, allowing seamless support for different symbol formats.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Assembly Processing Layer"
        ModuleDefinition["ModuleDefinition"]
        MethodDefinition["MethodDefinition"]
    end
    
    subgraph "Debug Information Model"
        MethodDebugInformation["MethodDebugInformation"]
        ScopeDebugInformation["ScopeDebugInformation"] 
        SequencePoint["SequencePoint"]
        VariableDebugInformation["VariableDebugInformation"]
        Document["Document"]
    end
    
    subgraph "Symbol Interface Layer"
        ISymbolReader["ISymbolReader"]
        ISymbolWriter["ISymbolWriter"]
        ISymbolReaderProvider["ISymbolReaderProvider"]
        ISymbolWriterProvider["ISymbolWriterProvider"]
    end
    
    subgraph "Symbol Providers"
        DefaultSymbolReaderProvider["DefaultSymbolReaderProvider"]
        PortablePdbReaderProvider["PortablePdbReaderProvider"]
        NativePdbReaderProvider["NativePdbReaderProvider"]
        MdbReaderProvider["MdbReaderProvider"]
    end
    
    subgraph "Format Implementations"
        PortablePdbReader["PortablePdbReader"]
        NativePdbReader["NativePdbReader"]
        MdbReader["MdbReader"]
    end
    
    ModuleDefinition --> MethodDefinition
    MethodDefinition --> MethodDebugInformation
    MethodDebugInformation --> ScopeDebugInformation
    MethodDebugInformation --> SequencePoint
    ScopeDebugInformation --> VariableDebugInformation
    SequencePoint --> Document
    
    ModuleDefinition --> ISymbolReaderProvider
    ISymbolReaderProvider --> ISymbolReader
    ISymbolReader --> MethodDebugInformation
    
    DefaultSymbolReaderProvider --> PortablePdbReaderProvider
    DefaultSymbolReaderProvider --> NativePdbReaderProvider
    DefaultSymbolReaderProvider --> MdbReaderProvider
    
    PortablePdbReaderProvider --> PortablePdbReader
    NativePdbReaderProvider --> NativePdbReader
    MdbReaderProvider --> MdbReader
    
    PortablePdbReader --> ISymbolReader
    NativePdbReader --> ISymbolReader
    MdbReader --> ISymbolReader
```

**Sources:** [Mono.Cecil.Cil/Symbols.cs:852-863](), [Mono.Cecil.Cil/Symbols.cs:860-863](), [Mono.Cecil.Cil/Symbols.cs:903-1023]()

## Symbol Reader/Writer Interface System

The core of the debug symbol architecture is built around four primary interfaces that provide abstraction over different symbol formats.

### Core Interfaces

```mermaid
classDiagram
    class ISymbolReader {
        <<interface>>
        +GetWriterProvider() ISymbolWriterProvider
        +ProcessDebugHeader(ImageDebugHeader) bool
        +Read(MethodDefinition) MethodDebugInformation
        +Read(ICustomDebugInformationProvider) Collection~CustomDebugInformation~
        +Dispose()
    }
    
    class ISymbolReaderProvider {
        <<interface>>
        +GetSymbolReader(ModuleDefinition, string) ISymbolReader
        +GetSymbolReader(ModuleDefinition, Stream) ISymbolReader
    }
    
    class ISymbolWriter {
        <<interface>>
        +GetReaderProvider() ISymbolReaderProvider
        +GetDebugHeader() ImageDebugHeader
        +Write(MethodDebugInformation)
        +Write()
        +Write(ICustomDebugInformationProvider)
        +Dispose()
    }
    
    class ISymbolWriterProvider {
        <<interface>>
        +GetSymbolWriter(ModuleDefinition, string) ISymbolWriter
        +GetSymbolWriter(ModuleDefinition, Stream) ISymbolWriter
    }
    
    ISymbolReaderProvider --> ISymbolReader : creates
    ISymbolWriterProvider --> ISymbolWriter : creates
    ISymbolReader --> ISymbolWriterProvider : provides
    ISymbolWriter --> ISymbolReaderProvider : provides
```

The `ISymbolReader` interface defines the contract for reading debug information from symbol files. The `ProcessDebugHeader` method validates that the symbol file matches the assembly, while `Read` methods extract debug information for methods and custom debug information providers.

The provider interfaces act as factories, creating appropriate readers and writers based on the module and file location. This abstraction allows the same code to work with different symbol formats transparently.

**Sources:** [Mono.Cecil.Cil/Symbols.cs:852-863](), [Mono.Cecil.Cil/Symbols.cs:860-863](), [Mono.Cecil.Cil/Symbols.cs:1114-1127](), [Mono.Cecil.Cil/Symbols.cs:1123-1127]()

## Debug Information Model

The debug information model represents the structured debug data that can be associated with methods, scopes, and other code elements. This model is format-agnostic and provides a unified view of debug information regardless of the underlying symbol format.

### Core Debug Information Types

```mermaid
classDiagram
    class DebugInformation {
        <<abstract>>
        +MetadataToken token
        +Collection~CustomDebugInformation~ CustomDebugInformations
    }
    
    class MethodDebugInformation {
        +MethodDefinition Method
        +Collection~SequencePoint~ SequencePoints
        +ScopeDebugInformation Scope
        +MethodDefinition StateMachineKickOffMethod
        +GetSequencePoint(Instruction) SequencePoint
        +GetSequencePointMapping() IDictionary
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
    
    DebugInformation <|-- MethodDebugInformation
    DebugInformation <|-- ScopeDebugInformation  
    DebugInformation <|-- VariableDebugInformation
    MethodDebugInformation --> ScopeDebugInformation : contains
    MethodDebugInformation --> SequencePoint : contains
    ScopeDebugInformation --> VariableDebugInformation : contains
    ScopeDebugInformation --> ScopeDebugInformation : nested
    SequencePoint --> Document : references
```

The `MethodDebugInformation` class serves as the root container for all debug information associated with a method. It contains sequence points that map IL offsets to source code locations, and a root scope that defines variable visibility and nested scopes.

`ScopeDebugInformation` represents lexical scopes within a method, containing local variables, constants, and import information. Scopes can be nested to reflect the block structure of the original source code.

**Sources:** [Mono.Cecil.Cil/Symbols.cs:721-850](), [Mono.Cecil.Cil/Symbols.cs:94-189](), [Mono.Cecil.Cil/Symbols.cs:300-345](), [Mono.Cecil.Cil/Symbols.cs:272-298]()

## Symbol Provider System

The symbol provider system automatically detects and loads the appropriate symbol reader based on the debug information available in the assembly and associated symbol files.

### Provider Resolution Flow

```mermaid
flowchart TD
    ModuleDefinition["ModuleDefinition.ReadModule()"] --> CheckEmbedded{"Has Embedded\nPortable PDB?"}
    CheckEmbedded -->|Yes| EmbeddedProvider["EmbeddedPortablePdbReaderProvider"]
    CheckEmbedded -->|No| CheckPdbFile{"PDB file exists?"}
    
    CheckPdbFile -->|Yes| CheckPortable{"IsPortablePdb()?"}
    CheckPortable -->|Yes| PortableProvider["PortablePdbReaderProvider"]
    CheckPortable -->|No| NativeProvider["NativePdbReaderProvider"]
    
    CheckPdbFile -->|No| CheckMdb{"MDB file exists?"}
    CheckMdb -->|Yes| MdbProvider["MdbReaderProvider"]
    CheckMdb -->|No| NoSymbols["null (no symbols)"]
    
    EmbeddedProvider --> EmbeddedReader["EmbeddedPortablePdbReader"]
    PortableProvider --> PortableReader["PortablePdbReader"]
    NativeProvider --> NativeReader["NativePdbReader"]
    MdbProvider --> MdbReader["MdbReader"]
    
    EmbeddedReader --> ISymbolReader["ISymbolReader"]
    PortableReader --> ISymbolReader
    NativeReader --> ISymbolReader
    MdbReader --> ISymbolReader
```

The `DefaultSymbolReaderProvider` implements this resolution logic, first checking for embedded Portable PDB information in the assembly's debug header, then looking for external symbol files with standard naming conventions.

**Sources:** [Mono.Cecil.Cil/Symbols.cs:903-1023](), [Mono.Cecil.Cil/Symbols.cs:917-955](), [Mono.Cecil.Cil/Symbols.cs:957-1022]()

### Symbol Format Detection

The provider system uses several techniques to identify symbol formats:

| Format | Detection Method | File Extension |
|--------|------------------|----------------|
| Embedded Portable PDB | `ImageDebugType.EmbeddedPortablePdb` in debug header | N/A (embedded) |
| Portable PDB | Magic signature `0x424a5342` in file header | `.pdb` |
| Native PDB | Header string "Microsoft C/C++ MSF 7.00" | `.pdb` |
| Mono MDB | Magic signature `0x45e82623fd7fa614` | `.mdb` |

**Sources:** [Mono.Cecil.Cil/Symbols.cs:974-982](), [Mono.Cecil.Cil/Symbols.cs:984-1003](), [Mono.Cecil.Cil/Symbols.cs:1005-1016]()

## Integration with Assembly Processing

Debug symbol reading is integrated into the assembly loading process through the `ModuleDefinition` class. When a module is loaded with symbol reading enabled, the appropriate symbol reader is created and associated with the module.

### Symbol Loading Process

```mermaid
sequenceDiagram
    participant Client
    participant ModuleDefinition
    participant ISymbolReaderProvider
    participant ISymbolReader
    participant MethodDefinition
    participant MethodDebugInformation
    
    Client->>ModuleDefinition: ReadModule(filename, parameters)
    ModuleDefinition->>ISymbolReaderProvider: GetSymbolReader(module, filename)
    ISymbolReaderProvider->>ISymbolReader: create reader
    ModuleDefinition->>ModuleDefinition: set symbol_reader
    
    Note over ModuleDefinition: Lazy loading on access
    
    Client->>MethodDefinition: DebugInformation property
    MethodDefinition->>ISymbolReader: Read(method)
    ISymbolReader->>MethodDebugInformation: create debug info
    MethodDebugInformation-->>MethodDefinition: return debug info
    MethodDefinition-->>Client: return debug info
```

Debug information is loaded lazily - the symbol reader is created when the module is loaded, but individual method debug information is only read when accessed through the `DebugInformation` property on `MethodDefinition`.

**Sources:** [Mono.Cecil.Cil/Symbols.cs:1230-1263](), [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:98-150]()

## Exception Handling

The symbol system defines specific exceptions for error conditions:

- `SymbolsNotFoundException` - Thrown when symbol files cannot be located
- `SymbolsNotMatchingException` - Thrown when symbol files don't match the assembly

The `DefaultSymbolReaderProvider` can be configured to suppress exceptions when symbols are not found by setting `throwIfNoSymbol` to false in the constructor.

**Sources:** [Mono.Cecil.Cil/Symbols.cs:865-882](), [Mono.Cecil.Cil/Symbols.cs:884-901](), [Mono.Cecil.Cil/Symbols.cs:907-915]()

---

# Page: Portable PDB

# Portable PDB

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.Cil/PortablePdb.cs](Mono.Cecil.Cil/PortablePdb.cs)
- [Test/Mono.Cecil.Tests/PortablePdbTests.cs](Test/Mono.Cecil.Tests/PortablePdbTests.cs)

</details>



The Portable PDB system in Mono.Cecil provides comprehensive support for reading and writing the Portable PDB debug symbol format. This includes both external .pdb files and embedded Portable PDB data within assemblies. The implementation handles all aspects of the Portable PDB specification including sequence points, local variables, import scopes, custom debug information, and source embedding.

For information about other debug symbol formats, see [Native Symbol Formats](#4.3). For the overall debug symbol architecture, see [Debug Symbol Architecture](#4.1).

## Format Overview

Portable PDB is a cross-platform debug symbol format that stores debug information in a structured metadata format similar to assembly metadata. Unlike native PDB formats, Portable PDB files are platform-independent and can be embedded directly within assemblies or stored as separate .pdb files.

**Portable PDB Architecture**

```mermaid
graph TB
    subgraph "Reader Providers"
        PortablePdbReaderProvider["PortablePdbReaderProvider"]
        EmbeddedPortablePdbReaderProvider["EmbeddedPortablePdbReaderProvider"]
    end
    
    subgraph "Readers"
        PortablePdbReader["PortablePdbReader"]
        EmbeddedPortablePdbReader["EmbeddedPortablePdbReader"]
    end
    
    subgraph "Writer Providers"
        PortablePdbWriterProvider["PortablePdbWriterProvider"]
        EmbeddedPortablePdbWriterProvider["EmbeddedPortablePdbWriterProvider"]
    end
    
    subgraph "Writers"
        PortablePdbWriter["PortablePdbWriter"]
        EmbeddedPortablePdbWriter["EmbeddedPortablePdbWriter"]
    end
    
    subgraph "Data Sources"
        ExternalPdb["External .pdb file"]
        EmbeddedPdb["Embedded PDB data"]
    end
    
    ExternalPdb --> PortablePdbReaderProvider
    EmbeddedPdb --> EmbeddedPortablePdbReaderProvider
    
    PortablePdbReaderProvider --> PortablePdbReader
    EmbeddedPortablePdbReaderProvider --> EmbeddedPortablePdbReader
    EmbeddedPortablePdbReader --> PortablePdbReader
    
    PortablePdbWriterProvider --> PortablePdbWriter
    EmbeddedPortablePdbWriterProvider --> EmbeddedPortablePdbWriter
    EmbeddedPortablePdbWriter --> PortablePdbWriter
```

Sources: [Mono.Cecil.Cil/PortablePdb.cs:1-705]()

## Core Components

The Portable PDB implementation consists of several key classes that handle different aspects of reading and writing debug information.

**Core Class Relationships**

```mermaid
classDiagram
    class PortablePdbReaderProvider {
        +GetSymbolReader(ModuleDefinition, string) ISymbolReader
        +GetSymbolReader(ModuleDefinition, Stream) ISymbolReader
    }
    
    class PortablePdbReader {
        -Image image
        -ModuleDefinition module
        -MetadataReader reader
        -MetadataReader debug_reader
        +Read(MethodDefinition) MethodDebugInformation
        +ProcessDebugHeader(ImageDebugHeader) bool
        +GetWriterProvider() ISymbolWriterProvider
    }
    
    class PortablePdbWriterProvider {
        +GetSymbolWriter(ModuleDefinition, string) ISymbolWriter
        +GetSymbolWriter(ModuleDefinition, Stream) ISymbolWriter
    }
    
    class PortablePdbWriter {
        -MetadataBuilder pdb_metadata
        -ModuleDefinition module
        -ImageWriter writer
        +Write(MethodDebugInformation) void
        +GetDebugHeader() ImageDebugHeader
        +GetReaderProvider() ISymbolReaderProvider
    }
    
    class EmbeddedPortablePdbReader {
        -PortablePdbReader reader
        +Read(MethodDefinition) MethodDebugInformation
        +ProcessDebugHeader(ImageDebugHeader) bool
    }
    
    class EmbeddedPortablePdbWriter {
        -Stream stream
        -PortablePdbWriter writer
        +Write(MethodDebugInformation) void
        +GetDebugHeader() ImageDebugHeader
    }
    
    PortablePdbReaderProvider --> PortablePdbReader
    PortablePdbWriterProvider --> PortablePdbWriter
    EmbeddedPortablePdbReader --> PortablePdbReader
    EmbeddedPortablePdbWriter --> PortablePdbWriter
```

Sources: [Mono.Cecil.Cil/PortablePdb.cs:22-589]()

## External Portable PDB Support

External Portable PDB files are stored separately from the assembly and referenced through debug header entries. The `PortablePdbReaderProvider` and `PortablePdbReader` classes handle reading these files.

### Reading External PDB Files

The `PortablePdbReaderProvider` locates and opens external .pdb files based on the assembly filename. It creates a `PortablePdbReader` instance that uses `ImageReader.ReadPortablePdb` to parse the PDB file structure.

```mermaid
sequenceDiagram
    participant Client
    participant Provider as "PortablePdbReaderProvider"
    participant Reader as "PortablePdbReader"
    participant ImageReader
    participant MetadataReader
    
    Client->>Provider: GetSymbolReader(module, fileName)
    Provider->>Provider: Open .pdb file
    Provider->>ImageReader: ReadPortablePdb(stream, fileName)
    ImageReader-->>Provider: Image
    Provider->>Reader: new PortablePdbReader(image, module)
    Reader->>MetadataReader: new MetadataReader(image, module)
    Provider-->>Client: PortablePdbReader
    
    Client->>Reader: Read(method)
    Reader->>MetadataReader: ReadSequencePoints(method)
    Reader->>MetadataReader: ReadScope(method)
    Reader->>MetadataReader: ReadStateMachineKickoffMethod(method)
    Reader-->>Client: MethodDebugInformation
```

Sources: [Mono.Cecil.Cil/PortablePdb.cs:22-45](), [Mono.Cecil.Cil/PortablePdb.cs:125-158]()

### Writing External PDB Files

The `PortablePdbWriter` creates external .pdb files with proper checksums and debug header entries. It generates both CodeView and PdbChecksum debug directory entries.

**Debug Header Structure**

| Entry Type | Purpose |
|------------|---------|
| CodeView | Contains RSDS signature, GUID, age, and PDB filename |
| PdbChecksum | Contains SHA256 hash algorithm name and checksum bytes |

Sources: [Mono.Cecil.Cil/PortablePdb.cs:340-401](), [Mono.Cecil.Cil/PortablePdb.cs:474-490]()

## Embedded Portable PDB Support

Embedded Portable PDB stores debug information directly within the assembly file, compressed using deflate compression. This eliminates the need for separate .pdb files.

### Embedded PDB Format

Embedded PDB data is stored in the assembly's debug directory with the `EmbeddedPortablePdb` type. The data format consists of:

1. **Magic signature**: `MPDB` (0x4D504442)
2. **Uncompressed size**: 4-byte integer
3. **Compressed data**: Deflate-compressed Portable PDB content

**Embedded PDB Processing Flow**

```mermaid
flowchart TD
    Assembly["Assembly with embedded PDB"] --> DebugHeader["Parse debug header"]
    DebugHeader --> FindEntry["Find EmbeddedPortablePdb entry"]
    FindEntry --> Extract["Extract embedded data"]
    Extract --> CheckSignature["Verify MPDB signature"]
    CheckSignature --> ReadSize["Read uncompressed size"]
    ReadSize --> Decompress["Deflate decompress"]
    Decompress --> CreateStream["Create memory stream"]
    CreateStream --> ParsePdb["Parse as Portable PDB"]
    ParsePdb --> DebugInfo["Debug information"]
```

Sources: [Mono.Cecil.Cil/PortablePdb.cs:184-196](), [Mono.Cecil.Cil/PortablePdb.cs:557-569]()

### Compression and Decompression

The `EmbeddedPortablePdbReaderProvider` handles decompression of embedded PDB data, while `EmbeddedPortablePdbWriter` handles compression during writing.

Sources: [Mono.Cecil.Cil/PortablePdb.cs:169-202](), [Mono.Cecil.Cil/PortablePdb.cs:501-589]()

## Debug Information Model

Portable PDB supports comprehensive debug information including sequence points, local variables, import scopes, and custom debug information.

**Debug Information Structure**

```mermaid
graph TB
    subgraph "Method Debug Information"
        MethodDebugInfo["MethodDebugInformation"]
        SequencePoints["Collection&lt;SequencePoint&gt;"]
        Scope["ScopeDebugInformation"]
        StateMachine["StateMachineKickOffMethod"]
        CustomDebugInfos["CustomDebugInformations"]
    end
    
    subgraph "Scope Information"
        Variables["VariableDebugInformation"]
        Constants["ConstantDebugInformation"]
        ImportScope["ImportScope"]
        NestedScopes["Nested Scopes"]
    end
    
    subgraph "Document Information"
        Documents["Document Collection"]
        SourceLink["SourceLinkDebugInformation"]
        EmbeddedSource["EmbeddedSourceDebugInformation"]
    end
    
    MethodDebugInfo --> SequencePoints
    MethodDebugInfo --> Scope
    MethodDebugInfo --> StateMachine
    MethodDebugInfo --> CustomDebugInfos
    
    Scope --> Variables
    Scope --> Constants
    Scope --> ImportScope
    Scope --> NestedScopes
    
    SequencePoints --> Documents
    Documents --> SourceLink
    Documents --> EmbeddedSource
```

Sources: [Test/Mono.Cecil.Tests/PortablePdbTests.cs:120-228](), [Test/Mono.Cecil.Tests/PortablePdbTests.cs:535-617]()

### Sequence Points and Source Mapping

Sequence points map IL instructions to source code locations. Each sequence point contains line numbers, column numbers, and document references.

### Local Variables and Constants

The scope system tracks local variables and constants with their names, types, and debug visibility. Variables include index information for runtime debugging, while constants store compile-time values.

Sources: [Test/Mono.Cecil.Tests/PortablePdbTests.cs:120-170](), [Test/Mono.Cecil.Tests/PortablePdbTests.cs:172-228]()

### Import Scopes

Import scopes represent using directives and namespace imports, supporting various import types:

| Import Type | Description |
|-------------|-------------|
| `ImportNamespace` | Standard namespace import |
| `ImportType` | Direct type import |
| `ImportAlias` | Namespace or type alias |
| `ImportNamespaceInAssembly` | Namespace from specific assembly |
| `DefineAssemblyAlias` | Assembly alias definition |
| `DefineTypeAlias` | Type alias definition |

Sources: [Test/Mono.Cecil.Tests/PortablePdbTests.cs:230-312]()

## Checksum and Validation

Portable PDB files include SHA256 checksums for integrity validation. The checksum calculation excludes the PDB ID field to enable deterministic builds.

**Checksum Calculation Process**

```mermaid
sequenceDiagram
    participant Writer as "PortablePdbWriter"
    participant Stream as "PDB Stream"
    participant SHA256
    
    Writer->>Writer: WritePdbFile()
    Writer->>Writer: WritePdbHeap() (with zero PDB ID)
    Writer->>Writer: WriteTableHeap()
    Writer->>Writer: WriteMetadata()
    
    Writer->>Stream: Seek to beginning
    Writer->>SHA256: Create hasher
    Writer->>SHA256: Hash entire file content
    SHA256-->>Writer: Checksum bytes
    
    Writer->>Writer: Extract GUID from checksum[0:16]
    Writer->>Writer: Extract timestamp from checksum[16:20]
    Writer->>Stream: Write PDB ID to heap
```

The PDB ID consists of:
- **GUID**: First 16 bytes of SHA256 hash
- **Timestamp**: Next 4 bytes of SHA256 hash

Sources: [Mono.Cecil.Cil/PortablePdb.cs:474-498](), [Test/Mono.Cecil.Tests/PortablePdbTests.cs:1157-1191]()

## GUID Mappings

The `PdbGuidMapping` class provides bidirectional mapping between GUIDs and debug metadata enumerations for document languages, hash algorithms, types, and vendors.

**Supported Mappings**

| Category | Examples |
|----------|----------|
| Languages | C#, VB.NET, C++, F#, JavaScript |
| Hash Algorithms | MD5, SHA1, SHA256 |
| Document Types | Text, Other |
| Vendors | Microsoft, Other |

The mapping system ensures consistent GUID usage across PDB operations and provides fallback handling for unknown GUIDs.

Sources: [Mono.Cecil.Cil/PortablePdb.cs:591-703]()

---

# Page: Native Symbol Formats

# Native Symbol Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.Cil/Symbols.cs](Mono.Cecil.Cil/Symbols.cs)
- [symbols/mdb/Mono.Cecil.Mdb/MdbReader.cs](symbols/mdb/Mono.Cecil.Mdb/MdbReader.cs)
- [symbols/mdb/Mono.Cecil.Mdb/MdbWriter.cs](symbols/mdb/Mono.Cecil.Mdb/MdbWriter.cs)
- [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs](symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs)
- [symbols/pdb/Mono.Cecil.Pdb/NativePdbWriter.cs](symbols/pdb/Mono.Cecil.Pdb/NativePdbWriter.cs)
- [symbols/pdb/Test/Mono.Cecil.Tests/PdbTests.cs](symbols/pdb/Test/Mono.Cecil.Tests/PdbTests.cs)

</details>



This document covers Mono.Cecil's support for native debug symbol formats, specifically the Windows Native PDB format and the Mono MDB format. These are the traditional debug symbol formats that existed before the .NET Portable PDB standard. For information about Portable PDB support, see [Portable PDB](#4.2). For the overall debug symbol architecture, see [Debug Symbol Architecture](#4.1).

## Overview

Mono.Cecil supports two native symbol formats through dedicated reader and writer implementations:

- **Native PDB**: The traditional Windows Program Database format used by Visual Studio and Windows debugging tools
- **MDB**: The Mono Debug Database format used by the Mono runtime and debugging tools

Both formats are supported through the extensible symbol provider system, allowing automatic format detection and consistent API usage regardless of the underlying format.

## Native Symbol Format Architecture

```mermaid
flowchart TD
    subgraph "Symbol Provider System"
        DefaultProvider["DefaultSymbolReaderProvider"]
        SymbolProvider["SymbolProvider"]
    end
    
    subgraph "Native PDB Support"
        PdbProvider["NativePdbReaderProvider"]
        PdbReader["NativePdbReader"]
        PdbWriter["NativePdbWriter"]
        MicrosoftCci["Microsoft.Cci.Pdb"]
    end
    
    subgraph "MDB Support"
        MdbProvider["MdbReaderProvider"]
        MdbReader["MdbReader"]
        MdbWriter["MdbWriter"]
        MonoSymbolWriter["MonoSymbolWriter"]
    end
    
    subgraph "Debug Information Model"
        MethodDebugInfo["MethodDebugInformation"]
        SequencePoints["SequencePoint"]
        ScopeInfo["ScopeDebugInformation"]
        Variables["VariableDebugInformation"]
    end
    
    DefaultProvider --> SymbolProvider
    SymbolProvider --> PdbProvider
    SymbolProvider --> MdbProvider
    
    PdbProvider --> PdbReader
    PdbReader --> MicrosoftCci
    PdbReader --> MethodDebugInfo
    
    MdbProvider --> MdbReader
    MdbReader --> MonoSymbolWriter
    MdbReader --> MethodDebugInfo
    
    MethodDebugInfo --> SequencePoints
    MethodDebugInfo --> ScopeInfo
    ScopeInfo --> Variables
    
    PdbWriter --> MicrosoftCci
    MdbWriter --> MonoSymbolWriter
```

**Sources:** [Mono.Cecil.Cil/Symbols.cs:903-1023](), [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:23-39](), [symbols/mdb/Mono.Cecil.Mdb/MdbReader.cs:21-38]()

## Native PDB Format Support

The Native PDB format is implemented through the `NativePdbReader` and `NativePdbWriter` classes, which use the Microsoft.Cci.Pdb library for low-level PDB file operations.

### PDB Reader Implementation

```mermaid
classDiagram
    class NativePdbReader {
        +Dictionary~string,Document~ documents
        +Dictionary~uint,PdbFunction~ functions
        +Dictionary~PdbScope,ImportDebugInformation~ imports
        +ProcessDebugHeader(ImageDebugHeader) bool
        +Read(MethodDefinition) MethodDebugInformation
        +ReadSequencePoints(PdbFunction, MethodDebugInformation)
        +ReadScopeAndLocals(PdbScope, MethodDebugInformation) ScopeDebugInformation
    }
    
    class PdbFunction {
        +uint token
        +uint length
        +PdbLines[] lines
        +PdbScope[] scopes
        +PdbIteratorScope[] iteratorScopes
        +PdbSynchronizationInformation synchronizationInformation
    }
    
    class PdbScope {
        +uint offset
        +uint length
        +PdbSlot[] slots
        +PdbConstant[] constants
        +string[] usedNamespaces
        +PdbScope[] scopes
    }
    
    NativePdbReader --> PdbFunction
    PdbFunction --> PdbScope
```

**Sources:** [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:23-150]()

The `NativePdbReader` processes debug headers to validate PDB files against assemblies using GUID matching, then reads debug information including:

- **Sequence Points**: Line number mappings from IL offsets to source code locations
- **Local Variables**: Variable names and scopes within methods  
- **Constants**: Compile-time constant values in local scopes
- **Import Information**: Using statements and namespace imports
- **Async/Iterator Information**: State machine debugging metadata

### PDB Format Detection

```mermaid
flowchart LR
    ImageDebug["ImageDebugHeader"] --> CodeViewEntry["CodeView Entry"]
    CodeViewEntry --> GuidCheck["GUID Validation"]
    GuidCheck --> Match["PDB Match"]
    GuidCheck --> NoMatch["No Match"]
    
    PdbFile["PDB File"] --> PdbInfo["PdbInfo"]
    PdbInfo --> GuidCompare["Compare GUID"]
    GuidCompare --> Match
```

**Sources:** [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:47-87]()

## MDB Format Support

The MDB format is Mono's debug symbol format, implemented through `MdbReader` and `MdbWriter` classes that interface with the Mono.CompilerServices.SymbolWriter library.

### MDB Reader Implementation

```mermaid
classDiagram    
    class MdbReader {
        +ModuleDefinition module
        +MonoSymbolFile symbol_file
        +Dictionary~string,Document~ documents
        +ProcessDebugHeader(ImageDebugHeader) bool
        +Read(MethodDefinition) MethodDebugInformation
        +ReadScopes(MethodEntry, MethodDebugInformation) ScopeDebugInformation[]
        +ReadLineNumbers(MethodEntry, MethodDebugInformation)
        +ReadLocalVariables(MethodEntry, ScopeDebugInformation[])
    }
    
    class MonoSymbolFile {
        +Guid Guid
        +GetMethodByToken(int) MethodEntry
        +GetSourceFile(int) SourceFileEntry
    }
    
    class MethodEntry {
        +GetLineNumberTable() LineNumberTable
        +GetCodeBlocks() CodeBlockEntry[]
        +GetLocals() LocalVariableEntry[]
    }
    
    MdbReader --> MonoSymbolFile
    MonoSymbolFile --> MethodEntry
```

**Sources:** [symbols/mdb/Mono.Cecil.Mdb/MdbReader.cs:40-78]()

The MDB reader validates symbol files by comparing the assembly MVID with the symbol file GUID, then extracts:

- **Line Number Tables**: Mapping IL offsets to source locations
- **Code Blocks**: Lexical scopes and compiler-generated blocks  
- **Local Variables**: Variable names, indices, and scope associations
- **Source Files**: Document references with checksums

### MDB Scope Processing

```mermaid
flowchart TD
    MethodEntry["MethodEntry"] --> CodeBlocks["GetCodeBlocks()"]
    CodeBlocks --> LexicalBlock["Lexical Block"]
    CodeBlocks --> CompilerBlock["Compiler Generated Block"]
    
    LexicalBlock --> ScopeInfo["ScopeDebugInformation"]
    CompilerBlock --> ScopeInfo
    
    ScopeInfo --> AddScope["AddScope Logic"]
    AddScope --> NestedScope["Nested in Parent Scope"]
    AddScope --> RootScope["Added to Root Scope"]
    
    MethodEntry --> Locals["GetLocals()"]
    Locals --> VariableInfo["VariableDebugInformation"]
    VariableInfo --> ScopeInfo
```

**Sources:** [symbols/mdb/Mono.Cecil.Mdb/MdbReader.cs:136-177]()

## Format Detection and Provider System

The symbol provider system automatically detects and loads the appropriate native symbol format based on file signatures and availability.

### Detection Flow

```mermaid
flowchart TD
    Start["Assembly + Symbol File"] --> DefaultProvider["DefaultSymbolReaderProvider"]
    DefaultProvider --> FileExists{"Symbol File Exists?"}
    
    FileExists -->|PDB exists| PdbCheck["Check PDB Signature"]
    FileExists -->|MDB exists| MdbCheck["Check MDB Signature"]
    FileExists -->|None| NoSymbols["No Symbols"]
    
    PdbCheck --> NativePdbHeader{"Native PDB Header?"}
    NativePdbHeader -->|Yes| LoadNativePdb["Load NativePdbReader"]
    NativePdbHeader -->|No| CheckPortable["Check Portable PDB"]
    
    MdbCheck --> MdbHeader{"MDB Header 0x45e82623fd7fa614?"}
    MdbHeader -->|Yes| LoadMdb["Load MdbReader"]
    MdbHeader -->|No| NoSymbols
    
    LoadNativePdb --> SymbolProvider["SymbolProvider.GetReaderProvider(NativePdb)"]
    LoadMdb --> SymbolProvider2["SymbolProvider.GetReaderProvider(Mdb)"]
```

**Sources:** [Mono.Cecil.Cil/Symbols.cs:917-1022]()

### Provider Loading

The `SymbolProvider` class dynamically loads symbol format implementations using reflection:

| Format | Assembly | Provider Class | Reader Class |
|--------|----------|----------------|--------------|
| Native PDB | `Mono.Cecil.Pdb.dll` | `NativePdbReaderProvider` | `NativePdbReader` |
| MDB | `Mono.Cecil.Mdb.dll` | `MdbReaderProvider` | `MdbReader` |

**Sources:** [Mono.Cecil.Cil/Symbols.cs:1032-1112]()

## Integration with Debug Information Model

Both native symbol formats integrate with the common debug information model through standardized interfaces:

### Common Debug Information Flow

```mermaid
flowchart LR
    subgraph "Native Formats"
        PdbFunction["PdbFunction (PDB)"]
        MethodEntry["MethodEntry (MDB)"]
    end
    
    subgraph "Common Model"
        MethodDebugInfo["MethodDebugInformation"]
        SequencePoints["Collection<SequencePoint>"]
        Scope["ScopeDebugInformation"]
        Variables["Collection<VariableDebugInformation>"]
        Constants["Collection<ConstantDebugInformation>"]
    end
    
    PdbFunction --> MethodDebugInfo
    MethodEntry --> MethodDebugInfo
    
    MethodDebugInfo --> SequencePoints
    MethodDebugInfo --> Scope
    Scope --> Variables
    Scope --> Constants
```

**Sources:** [Mono.Cecil.Cil/Symbols.cs:721-850](), [symbols/pdb/Mono.Cecil.Pdb/NativePdbReader.cs:98-150](), [symbols/mdb/Mono.Cecil.Mdb/MdbReader.cs:63-78]()

Both readers populate the same `MethodDebugInformation` structure, allowing consumers to work with debug information uniformly regardless of the underlying native format. The abstraction handles format-specific details like different scope representations, variable encoding schemes, and metadata organization internally.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.csproj](Mono.Cecil.csproj)
- [Mono.Cecil.nuspec](Mono.Cecil.nuspec)
- [Mono.Cecil.sln](Mono.Cecil.sln)
- [ProjectInfo.cs](ProjectInfo.cs)

</details>



This document explains how the Mono.Cecil project is organized, including its solution structure, project dependencies, build configuration, and distribution packaging. It covers the physical organization of the codebase and how the various components are built and packaged for distribution.

For information about NuGet package distribution and versioning details, see [Packages and Distribution](#5.1). For build system configuration and MSBuild project details, see [Build Configuration](#5.2).

## Solution Organization

The Mono.Cecil project is organized as a multi-project Visual Studio solution containing the core library, extension packages, symbol format support, and comprehensive test suites.

### Solution Structure

```mermaid
graph TB
    subgraph "Core Projects"
        Cecil["Mono.Cecil<br/>{16C3FA32-4775-497F-8794-DD5AF13CFE22}"]
        Rocks["Mono.Cecil.Rocks<br/>{70E05599-64EE-4C11-A2F8-EE4113309039}"]
    end
    
    subgraph "Symbol Format Support"
        Pdb["Mono.Cecil.Pdb<br/>{4D22D51C-4230-46AF-8657-4FD757D9C8BC}"]
        Mdb["Mono.Cecil.Mdb<br/>{5A5F84B1-DD1A-4134-932C-C3AF5BDAD391}"]
    end
    
    subgraph "Test Projects"
        CecilTests["Mono.Cecil.Tests<br/>{EA7ADB7D-9FC1-4B4C-BBE9-359DD5B2E345}"]
        RocksTests["Mono.Cecil.Rocks.Tests<br/>{EF768F7A-3C08-45EE-8A7E-BB5A81BADB7B}"]
        PdbTests["Mono.Cecil.Pdb.Tests<br/>{50FC1815-A653-48D0-95E2-DB48CB01F4E1}"]
        MdbTests["Mono.Cecil.Mdb.Tests<br/>{901E005D-CD64-4DC5-8CD0-4A49A7B0AF71}"]
    end
    
    Cecil --> Rocks
    Cecil --> Pdb
    Cecil --> Mdb
    Cecil --> CecilTests
    Rocks --> RocksTests
    Pdb --> PdbTests
    Mdb --> MdbTests
```

**Sources:** [Mono.Cecil.sln:1-67]()

### Project Dependencies

The solution follows a clear dependency hierarchy where all extension and symbol format projects depend on the core `Mono.Cecil` assembly:

| Project | Dependencies | Purpose |
|---------|-------------|---------|
| `Mono.Cecil` | None | Core assembly manipulation library |
| `Mono.Cecil.Rocks` | `Mono.Cecil` | Utility extensions and helper methods |
| `Mono.Cecil.Pdb` | `Mono.Cecil` | Windows PDB debug symbol support |
| `Mono.Cecil.Mdb` | `Mono.Cecil` | Mono MDB debug symbol support |

## Physical Directory Structure

The project follows a logical directory structure that mirrors the solution organization:

```mermaid
graph TD
    Root["/"] --> Cecil["Mono.Cecil.csproj<br/>Core library"]
    Root --> Rocks["rocks/<br/>Extensions"]
    Root --> Symbols["symbols/<br/>Debug formats"]
    Root --> Test["Test/<br/>Core tests"]
    Root --> ProjectInfo["ProjectInfo.cs<br/>Assembly metadata"]
    Root --> Nuspec["Mono.Cecil.nuspec<br/>Package definition"]
    
    Rocks --> RocksProj["Mono.Cecil.Rocks.csproj"]
    Rocks --> RocksTest["Test/Mono.Cecil.Rocks.Tests.csproj"]
    
    Symbols --> Pdb["pdb/Mono.Cecil.Pdb.csproj"]
    Symbols --> PdbTest["pdb/Test/Mono.Cecil.Pdb.Tests.csproj"]
    Symbols --> Mdb["mdb/Mono.Cecil.Mdb.csproj"]
    Symbols --> MdbTest["mdb/Test/Mono.Cecil.Mdb.Tests.csproj"]
    
    Test --> TestProj["Mono.Cecil.Tests.csproj"]
```

**Sources:** [Mono.Cecil.sln:1-67](), [Mono.Cecil.nuspec:21-41]()

## Core Project Configuration

The main `Mono.Cecil` project uses modern SDK-style project format with multi-targeting support for both .NET Framework 4.0 and .NET Standard 2.0.

### Source Organization

The core project includes source files from multiple namespace directories:

```mermaid
graph LR
    CecilProj["Mono.Cecil.csproj"] --> Includes["Source Includes"]
    
    Includes --> ProjectInfoCs["ProjectInfo.cs<br/>Assembly metadata"]
    Includes --> MonoCs["Mono/*.cs<br/>Shared utilities"]
    Includes --> CecilCs["Mono.Cecil/*.cs<br/>Core types"]
    Includes --> CilCs["Mono.Cecil.Cil/*.cs<br/>IL processing"]
    Includes --> MetadataCs["Mono.Cecil.Metadata/*.cs<br/>Metadata tables"]
    Includes --> PECs["Mono.Cecil.PE/*.cs<br/>PE file format"]
    Includes --> CollectionsCs["Mono.Collections.Generic/*.cs<br/>Collections"]
    Includes --> CryptoCs["Mono.Security.Cryptography/*.cs<br/>Cryptography"]
```

**Sources:** [Mono.Cecil.csproj:5-14]()

### Target Frameworks

The project targets multiple frameworks to provide broad compatibility:

| Framework | Purpose | Binary Location |
|-----------|---------|-----------------|
| `netstandard2.0` | Cross-platform .NET Standard support | `bin\Release\netstandard2.0\` |
| `net40` | Legacy .NET Framework support | `bin\Release\net40\` |

**Sources:** [Mono.Cecil.csproj:3](), [Mono.Cecil.nuspec:17-18]()

## Assembly Metadata and Versioning

Project-wide assembly metadata is centralized in the `ProjectInfo.cs` file, which is included by all projects in the solution:

```mermaid
graph TB
    ProjectInfo["ProjectInfo.cs"] --> Metadata["Assembly Metadata"]
    
    Metadata --> Product["AssemblyProduct: Consts.AssemblyName"]
    Metadata --> Copyright["AssemblyCopyright: © 2008 - 2018 Jb Evain"]
    Metadata --> Version["AssemblyVersion: 0.11.6.0"]
    Metadata --> FileVersion["AssemblyFileVersion: 0.11.6.0"]
    Metadata --> InfoVersion["AssemblyInformationalVersion: 0.11.6.0"]
    Metadata --> ComVisible["ComVisible: false"]
```

All projects in the solution reference this shared metadata file to ensure consistent versioning across all assemblies.

**Sources:** [ProjectInfo.cs:13-20]()

## Package Distribution Structure

The NuGet package bundles all core assemblies and their symbol format extensions into a single distribution package:

### Package Metadata

| Property | Value |
|----------|-------|
| Package ID | `Mono.Cecil` |
| Version | `0.11.6.0` |
| Author | Jb Evain |
| License | MIT |
| Target Frameworks | .NET Framework 4.0, .NET Standard 2.0 |

**Sources:** [Mono.Cecil.nuspec:4-19]()

### Assembly Distribution Layout

```mermaid
graph TB
    Package["Mono.Cecil NuGet Package"] --> Net40["lib/net40/"]
    Package --> NetStandard["lib/netstandard2.0/"]
    
    Net40 --> CecilNet40["Mono.Cecil.dll + .pdb"]
    Net40 --> RocksNet40["Mono.Cecil.Rocks.dll + .pdb"]
    Net40 --> PdbNet40["Mono.Cecil.Pdb.dll + .pdb"]
    Net40 --> MdbNet40["Mono.Cecil.Mdb.dll + .pdb"]
    
    NetStandard --> CecilStandard["Mono.Cecil.dll + .pdb"]
    NetStandard --> RocksStandard["Mono.Cecil.Rocks.dll + .pdb"]
    NetStandard --> PdbStandard["Mono.Cecil.Pdb.dll + .pdb"]
    NetStandard --> MdbStandard["Mono.Cecil.Mdb.dll + .pdb"]
```

The package includes both release binaries and debugging symbols (`.pdb` files) for all assemblies across both target frameworks, providing a complete development and debugging experience.

**Sources:** [Mono.Cecil.nuspec:21-41]()

---

# Page: Packages and Distribution

# Packages and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil.nuspec](Mono.Cecil.nuspec)
- [ProjectInfo.cs](ProjectInfo.cs)

</details>



## Purpose and Scope

This document covers how Mono.Cecil is packaged and distributed to developers, including the NuGet package structure, constituent assemblies, target framework support, and distribution model. It explains the relationship between the different assemblies that make up the Mono.Cecil ecosystem and how they are made available to consumers.

For information about the internal project structure and build configuration, see [Build Configuration](#5.2).

## NuGet Package Structure

Mono.Cecil is distributed as a single NuGet package that contains multiple assemblies targeting different frameworks and providing different functionality layers.

### Package Metadata

The main NuGet package is defined in [Mono.Cecil.nuspec:1-21]() and contains the following key properties:

| Property | Value |
|----------|-------|
| Package ID | `Mono.Cecil` |
| Version | `0.11.6.0` |
| Author | Jb Evain |
| License | MIT |
| Target Frameworks | .NET Framework 4.0, .NET Standard 2.0 |

**Package Structure Diagram**

```mermaid
graph TB
    subgraph Package["Mono.Cecil NuGet Package"]
        subgraph Net40["lib/net40"]
            CoreNet40["Mono.Cecil.dll"]
            RocksNet40["Mono.Cecil.Rocks.dll"]
            MdbNet40["Mono.Cecil.Mdb.dll"]
            PdbNet40["Mono.Cecil.Pdb.dll"]
        end
        
        subgraph NetStd20["lib/netstandard2.0"]
            CoreNetStd["Mono.Cecil.dll"]
            RocksNetStd["Mono.Cecil.Rocks.dll"]
            MdbNetStd["Mono.Cecil.Mdb.dll"]
            PdbNetStd["Mono.Cecil.Pdb.dll"]
        end
    end
    
    Package --> Net40
    Package --> NetStd20
```

Sources: [Mono.Cecil.nuspec:21-41]()

## Core Assemblies

The Mono.Cecil distribution consists of four main assemblies, each providing distinct functionality:

### Assembly Responsibilities

```mermaid
graph LR
    subgraph Core["Core Assembly Manipulation"]
        Cecil["Mono.Cecil.dll<br/>ModuleDefinition<br/>AssemblyReader<br/>AssemblyWriter<br/>TypeSystem"]
    end
    
    subgraph Extensions["Utility Extensions"]
        Rocks["Mono.Cecil.Rocks.dll<br/>Extension methods<br/>Helper utilities"]
    end
    
    subgraph Debug["Debug Symbol Support"]
        Mdb["Mono.Cecil.Mdb.dll<br/>Mono MDB format<br/>MdbReader<br/>MdbWriter"]
        Pdb["Mono.Cecil.Pdb.dll<br/>Windows PDB format<br/>NativePdbReader<br/>NativePdbWriter"]
    end
    
    Rocks --> Cecil
    Mdb --> Cecil
    Pdb --> Cecil
```

### Assembly Details

| Assembly | Purpose | Key Classes |
|----------|---------|-------------|
| `Mono.Cecil.dll` | Core assembly manipulation functionality | `ModuleDefinition`, `AssemblyReader`, `AssemblyWriter`, `TypeDefinition` |
| `Mono.Cecil.Rocks.dll` | Extension methods and utility functions | Various extension methods for core types |
| `Mono.Cecil.Mdb.dll` | Mono Debug Database symbol support | `MdbReader`, `MdbWriter` |
| `Mono.Cecil.Pdb.dll` | Windows Program Database symbol support | `NativePdbReader`, `NativePdbWriter` |

Sources: [Mono.Cecil.nuspec:22-40]()

## Target Framework Support

Mono.Cecil provides binaries for two target frameworks to ensure broad compatibility across the .NET ecosystem.

### Framework Matrix

```mermaid
graph TB
    subgraph Frameworks["Target Frameworks"]
        Net40[".NET Framework 4.0<br/>Full Framework<br/>Windows-centric"]
        NetStd20[".NET Standard 2.0<br/>Cross-platform<br/>Modern .NET"]
    end
    
    subgraph Usage["Supported Runtimes"]
        NetFx[">.NET Framework 4.0+<br/>.NET Framework 4.5+<br/>.NET Framework 4.6+<br/>.NET Framework 4.7+<br/>.NET Framework 4.8+"]
        NetCore[">.NET Core 2.0+<br/>.NET 5+<br/>.NET 6+<br/>.NET 7+<br/>.NET 8+"]
        Mono["Mono Runtime<br/>Unity<br/>Xamarin"]
    end
    
    Net40 --> NetFx
    NetStd20 --> NetCore
    NetStd20 --> Mono
```

### Framework Dependencies

The package declares explicit framework dependencies in [Mono.Cecil.nuspec:16-19]():

- `.NETFramework4.0`: No additional dependencies
- `.NETStandard2.0`: No additional dependencies

This indicates that Mono.Cecil is self-contained and does not require additional NuGet package dependencies.

Sources: [Mono.Cecil.nuspec:16-19]()

## Version Management

Version information is centrally managed through assembly attributes defined in [ProjectInfo.cs:1-21]().

### Version Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `AssemblyVersion` | `0.11.6.0` | Strong naming and binding |
| `AssemblyFileVersion` | `0.11.6.0` | File system version |
| `AssemblyInformationalVersion` | `0.11.6.0` | Display version |

All assemblies in the package share the same version number, ensuring consistency across the distribution.

**Version Flow Diagram**

```mermaid
graph TD
    ProjectInfo["ProjectInfo.cs<br/>Central version definition"]
    
    subgraph Assemblies["Generated Assemblies"]
        CoreDll["Mono.Cecil.dll<br/>0.11.6.0"]
        RocksDll["Mono.Cecil.Rocks.dll<br/>0.11.6.0"]
        MdbDll["Mono.Cecil.Mdb.dll<br/>0.11.6.0"]
        PdbDll["Mono.Cecil.Pdb.dll<br/>0.11.6.0"]
    end
    
    NuGetPkg["NuGet Package<br/>Mono.Cecil 0.11.6.0"]
    
    ProjectInfo --> CoreDll
    ProjectInfo --> RocksDll
    ProjectInfo --> MdbDll
    ProjectInfo --> PdbDll
    
    CoreDll --> NuGetPkg
    RocksDll --> NuGetPkg
    MdbDll --> NuGetPkg
    PdbDll --> NuGetPkg
```

Sources: [ProjectInfo.cs:18-20]()

## Distribution Model

Mono.Cecil follows a unified distribution model where all assemblies are packaged together in a single NuGet package, rather than being distributed as separate packages.

### Package Benefits

- **Unified Versioning**: All components share the same version, ensuring compatibility
- **Simplified Dependency Management**: Single package reference instead of multiple
- **Complete Functionality**: All symbol format support included by default
- **Framework Flexibility**: Automatic framework selection based on target project

### File Inclusion Strategy

The NuGet package includes both the compiled assemblies (`.dll`) and their corresponding debug symbols (`.pdb`) for each target framework, as defined in [Mono.Cecil.nuspec:21-41]().

This approach ensures that developers have access to debugging information regardless of which target framework they're using.

Sources: [Mono.Cecil.nuspec:21-41](), [ProjectInfo.cs:13-20]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Mono.Cecil.Tests.props](Mono.Cecil.Tests.props)
- [Mono.Cecil.csproj](Mono.Cecil.csproj)
- [Mono.Cecil.sln](Mono.Cecil.sln)
- [Test/Mono.Cecil.Tests.csproj](Test/Mono.Cecil.Tests.csproj)
- [rocks/Test/Mono.Cecil.Rocks.Tests.csproj](rocks/Test/Mono.Cecil.Rocks.Tests.csproj)
- [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj](symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj)
- [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj](symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj)

</details>



This document explains the MSBuild project files, solution structure, and build system configuration for the Mono.Cecil codebase. It covers how the projects are organized, configured for multi-targeting, and built across different platforms and .NET versions.

For information about NuGet package structure and distribution, see [Packages and Distribution](#5.1). For information about the test framework and execution, see [Test Infrastructure](#6.1).

## Solution Structure

The Mono.Cecil solution is organized into core libraries, debug symbol extensions, utility extensions, and their corresponding test projects.

### Project Organization

```mermaid
graph TB
    subgraph "Core Library"
        cecil["Mono.Cecil<br/>(Main Assembly)"]
    end
    
    subgraph "Debug Symbol Extensions"
        pdb["Mono.Cecil.Pdb<br/>(Windows PDB Support)"]
        mdb["Mono.Cecil.Mdb<br/>(Mono MDB Support)"]
    end
    
    subgraph "Utility Extensions"
        rocks["Mono.Cecil.Rocks<br/>(Helper Extensions)"]
    end
    
    subgraph "Test Projects"
        cecilTests["Mono.Cecil.Tests"]
        pdbTests["Mono.Cecil.Pdb.Tests"]
        mdbTests["Mono.Cecil.Mdb.Tests"]
        rocksTests["Mono.Cecil.Rocks.Tests"]
    end
    
    cecil --> pdb
    cecil --> mdb
    cecil --> rocks
    
    cecil --> cecilTests
    pdb --> pdbTests
    mdb --> mdbTests
    rocks --> rocksTests
    cecilTests --> pdbTests
    cecilTests --> mdbTests
    cecilTests --> rocksTests
```

Sources: [Mono.Cecil.sln:6-21]()

### Project Dependencies

The solution defines eight projects with specific dependency relationships managed through `ProjectReference` elements.

| Project | Dependencies | Purpose |
|---------|-------------|---------|
| `Mono.Cecil` | None | Core assembly manipulation library |
| `Mono.Cecil.Pdb` | `Mono.Cecil` | Windows PDB debug symbol support |
| `Mono.Cecil.Mdb` | `Mono.Cecil` | Mono MDB debug symbol support |
| `Mono.Cecil.Rocks` | `Mono.Cecil` | Utility extension methods |
| `Mono.Cecil.Tests` | `Mono.Cecil`, `Mono.Cecil.Pdb`, `Mono.Cecil.Mdb` | Core library tests |
| `Mono.Cecil.Pdb.Tests` | `Mono.Cecil`, `Mono.Cecil.Tests`, `Mono.Cecil.Pdb` | PDB-specific tests |
| `Mono.Cecil.Mdb.Tests` | `Mono.Cecil`, `Mono.Cecil.Tests`, `Mono.Cecil.Mdb` | MDB-specific tests |
| `Mono.Cecil.Rocks.Tests` | `Mono.Cecil`, `Mono.Cecil.Tests`, `Mono.Cecil.Rocks` | Rocks-specific tests |

Sources: [Test/Mono.Cecil.Tests.csproj:12-21](), [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj:7-15](), [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj:7-15](), [rocks/Test/Mono.Cecil.Rocks.Tests.csproj:7-15]()

## Build Properties and Configuration

The build system uses MSBuild's `Directory.Build.props` mechanism to share common configuration across all projects in the solution.

### Property Inheritance Structure

```mermaid
graph TD
    dirBuildProps["Directory.Build.props<br/>(Root Configuration)"]
    testProps["Mono.Cecil.Tests.props<br/>(Test-Specific Properties)"]
    cecilOverrides["Mono.Cecil.overrides<br/>(Optional Overrides)"]
    
    subgraph "Core Projects"
        cecilProj["Mono.Cecil.csproj"]
        pdbProj["Mono.Cecil.Pdb.csproj"]
        mdbProj["Mono.Cecil.Mdb.csproj"]
        rocksProj["Mono.Cecil.Rocks.csproj"]
    end
    
    subgraph "Test Projects"
        cecilTestProj["Mono.Cecil.Tests.csproj"]
        pdbTestProj["Mono.Cecil.Pdb.Tests.csproj"]
        mdbTestProj["Mono.Cecil.Mdb.Tests.csproj"]
        rocksTestProj["Mono.Cecil.Rocks.Tests.csproj"]
    end
    
    dirBuildProps --> cecilProj
    dirBuildProps --> pdbProj
    dirBuildProps --> mdbProj
    dirBuildProps --> rocksProj
    
    dirBuildProps --> cecilTestProj
    dirBuildProps --> pdbTestProj
    dirBuildProps --> mdbTestProj
    dirBuildProps --> rocksTestProj
    
    testProps --> cecilTestProj
    testProps --> pdbTestProj
    testProps --> mdbTestProj
    testProps --> rocksTestProj
    
    cecilOverrides -.-> dirBuildProps
```

Sources: [Directory.Build.props:1-31](), [Mono.Cecil.Tests.props:1-16]()

### Core Build Properties

The `Directory.Build.props` file establishes fundamental build behavior for all projects:

| Property | Value | Purpose |
|----------|-------|---------|
| `EnableDefaultItems` | `false` | Disables implicit file inclusion |
| `GenerateAssemblyInfo` | `false` | Uses custom assembly info |
| `IsPackable` | `false` | Prevents NuGet package generation by default |
| `Configurations` | `Debug;Release` | Defines available build configurations |
| `SignAssembly` | `true` | Enables strong name signing |
| `AssemblyOriginatorKeyFile` | `cecil.snk` | Specifies signing key file |
| `LangVersion` | `latest` | Uses latest C# language features |

Sources: [Directory.Build.props:2-13]()

### Conditional Configuration

The build system applies different settings based on target framework and platform:

```mermaid
graph TD
    targetFramework{"Target Framework"}
    
    targetFramework -->|"net40"| net40Config["DisableImplicitFrameworkReferences = true<br/>Add Microsoft.NETFramework.ReferenceAssemblies<br/>Reference System and System.Core"]
    
    targetFramework -->|"netstandard2.0 OR net8.0"| netCoreConfig["DefineConstants += NET_CORE"]
    
    platform{"Platform"}
    platform -->|"Non-Windows"| publicSign["PublicSign = true"]
    platform -->|"Windows"| strongName["Standard Strong Name Signing"]
```

Sources: [Directory.Build.props:10-26]()

## Target Framework Support

Mono.Cecil supports multiple .NET implementations through multi-targeting configuration.

### Target Framework Matrix

| Project Type | Target Frameworks | Purpose |
|-------------|------------------|---------|
| Core Libraries | `netstandard2.0`, `net40` | Maximum compatibility across .NET implementations |
| Test Projects | `net8.0`, `net40` | Test on modern and legacy .NET versions |

Sources: [Mono.Cecil.csproj:3](), [Test/Mono.Cecil.Tests.csproj:4]()

### Framework-Specific Dependencies

```mermaid
graph TB
    subgraph "net40 Target"
        net40Deps["Microsoft.NETFramework.ReferenceAssemblies.net40<br/>System<br/>System.Core"]
    end
    
    subgraph "net8.0 Target (Tests Only)"
        net8Deps["Microsoft.CodeAnalysis.CSharp 2.10.0"]
    end
    
    subgraph "All Targets"
        commonDeps["Microsoft.SourceLink.GitHub 1.0.0"]
    end
    
    net40Target["net40"] --> net40Deps
    net8Target["net8.0"] --> net8Deps
    allTargets["All Projects"] --> commonDeps
```

Sources: [Directory.Build.props:17-26](), [Test/Mono.Cecil.Tests.csproj:6-10]()

## Assembly Signing and Security

All Mono.Cecil assemblies are signed with a strong name for security and versioning purposes.

### Signing Configuration

The signing configuration handles cross-platform differences:

| Platform | Signing Method | Configuration |
|----------|---------------|---------------|
| Windows | Full signing | `SignAssembly=true`, uses `cecil.snk` |
| Non-Windows | Public sign | `PublicSign=true`, `SignAssembly=true` |

Sources: [Directory.Build.props:7-9]()

### Key File Location

The signing key is located at the solution root and referenced by all projects through the `AssemblyOriginatorKeyFile` property pointing to `$(MSBuildThisFileDirectory)\cecil.snk`.

Sources: [Directory.Build.props:9]()

## Test Configuration

Test projects share common configuration through the `Mono.Cecil.Tests.props` file.

### Test Dependencies

All test projects include the same NUnit-based testing stack:

| Package | Version | Purpose |
|---------|---------|---------|
| `NUnit` | 3.14.0 | Test framework |
| `Microsoft.NET.Test.Sdk` | 17.9.0 | Test execution platform |
| `NUnit3TestAdapter` | 4.5.0 | Visual Studio test adapter |

Sources: [Mono.Cecil.Tests.props:6-14]()

### Test Project Structure

```mermaid
graph TB
    baseTestProps["Mono.Cecil.Tests.props<br/>IsTestProject = true<br/>Common NUnit packages"]
    
    subgraph "Test Projects Import Structure"
        cecilTests["Mono.Cecil.Tests.csproj<br/>TargetFrameworks: net8.0;net40"]
        pdbTests["Mono.Cecil.Pdb.Tests.csproj<br/>TargetFrameworks: net8.0;net40"]
        mdbTests["Mono.Cecil.Mdb.Tests.csproj<br/>TargetFrameworks: net8.0;net40"]
        rocksTests["Mono.Cecil.Rocks.Tests.csproj<br/>TargetFrameworks: net8.0;net40"]
    end
    
    baseTestProps --> cecilTests
    baseTestProps --> pdbTests
    baseTestProps --> mdbTests
    baseTestProps --> rocksTests
```

Sources: [Mono.Cecil.Tests.props:2-3](), [Test/Mono.Cecil.Tests.csproj:2](), [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj:2]()

### Source File Organization

Test projects use wildcard patterns to include source files, with each test project including both shared test infrastructure and project-specific tests.

Sources: [Test/Mono.Cecil.Tests.csproj:23-28](), [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj:18-22]()

## Build Customization

The build system supports customization through an optional override mechanism.

### Override System

The `Directory.Build.props` file checks for an optional `Mono.Cecil.overrides` file that can customize build behavior:

```xml
<CecilOverrides Condition="'$(CecilOverrides)' == ''">
  $([MSBuild]::GetDirectoryNameOfFileAbove($(MSBuildProjectDirectory), Mono.Cecil.overrides))\Mono.Cecil.overrides
</CecilOverrides>
<Import Project="$(CecilOverrides)" Condition="Exists('$(CecilOverrides)')" />
```

This allows developers to customize build properties without modifying the main build files.

Sources: [Directory.Build.props:28-30]()

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Mono.Cecil.Tests.props](Mono.Cecil.Tests.props)
- [Mono.Cecil/ExportedType.cs](Mono.Cecil/ExportedType.cs)
- [Test/Mono.Cecil.Tests.csproj](Test/Mono.Cecil.Tests.csproj)
- [Test/Mono.Cecil.Tests/BaseTestFixture.cs](Test/Mono.Cecil.Tests/BaseTestFixture.cs)
- [Test/Mono.Cecil.Tests/ModuleTests.cs](Test/Mono.Cecil.Tests/ModuleTests.cs)
- [Test/Mono.Cecil.Tests/ResolveTests.cs](Test/Mono.Cecil.Tests/ResolveTests.cs)
- [Test/Resources/assemblies/TypeForwarderLoop1.dll](Test/Resources/assemblies/TypeForwarderLoop1.dll)
- [Test/Resources/assemblies/TypeForwarderLoop2.dll](Test/Resources/assemblies/TypeForwarderLoop2.dll)
- [rocks/Test/Mono.Cecil.Rocks.Tests.csproj](rocks/Test/Mono.Cecil.Rocks.Tests.csproj)
- [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj](symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj)
- [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj](symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj)

</details>



This document covers the testing infrastructure and development practices used in the Mono.Cecil project. It provides guidance for contributors working on the codebase, including how to run tests, understand the test framework, and follow established development patterns. For information about the overall project structure and packaging, see [Project Structure](#5).

## Test Infrastructure

Mono.Cecil uses a comprehensive test infrastructure built on NUnit, centered around the `BaseTestFixture` class that provides utilities for testing assembly manipulation scenarios.

### BaseTestFixture Architecture

The test infrastructure is organized around several key components that work together to provide a robust testing environment:

```mermaid
graph TB
    BaseTestFixture["BaseTestFixture"]
    TestRunner["TestRunner"]
    TestCase["TestCase"]
    ModuleTestCase["ModuleTestCase"]
    CSharpTestCase["CSharpTestCase"]
    ILTestCase["ILTestCase"]
    CompilationService["CompilationService"]
    
    BaseTestFixture --> TestRunner
    BaseTestFixture --> TestCase
    TestCase --> ModuleTestCase
    TestCase --> CSharpTestCase
    TestCase --> ILTestCase
    TestRunner --> TestCase
    CSharpTestCase --> CompilationService
    ILTestCase --> CompilationService
    
    TestRunner --> ReadDeferred["ReadDeferred Mode"]
    TestRunner --> ReadImmediate["ReadImmediate Mode"]
    TestRunner --> WriteFromDeferred["WriteFromDeferred Mode"]
    TestRunner --> WriteFromImmediate["WriteFromImmediate Mode"]
```

The `BaseTestFixture` class provides several categories of functionality:

**Platform Detection**: Methods like `IgnoreOnMono()`, `IgnoreOnCoreClr()`, and `OnlyOnWindows()` allow tests to be conditionally executed based on the runtime environment [Test/Mono.Cecil.Tests/BaseTestFixture.cs:27-43]().

**Resource Management**: Utility methods for accessing test resources including assemblies, C# source files, and IL files [Test/Mono.Cecil.Tests/BaseTestFixture.cs:45-83]().

**Test Execution**: The `TestModule()`, `TestCSharp()`, and `TestIL()` methods provide standardized ways to execute tests with different input sources [Test/Mono.Cecil.Tests/BaseTestFixture.cs:126-139]().

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:25-157]()

### Test Execution Patterns

Tests in Mono.Cecil follow a consistent execution pattern that validates functionality across multiple scenarios:

```mermaid
flowchart TD
    TestStart["Test Starts"]
    TestCase["Create TestCase"]
    ReadDeferred["Run ReadDeferred"]
    ReadImmediate["Run ReadImmediate"]
    WriteFromDeferred["Run WriteFromDeferred"]
    WriteFromImmediate["Run WriteFromImmediate"]
    TestEnd["Test Complete"]
    
    TestStart --> TestCase
    TestCase --> ReadDeferred
    ReadDeferred --> ReadImmediate
    ReadImmediate --> WriteFromDeferred
    WriteFromDeferred --> WriteFromImmediate
    WriteFromImmediate --> TestEnd
```

Each test runs through four execution modes handled by the `TestRunner` class:

1. **ReadDeferred**: Loads the module with deferred reading mode
2. **ReadImmediate**: Loads the module with immediate reading mode  
3. **WriteFromDeferred**: Loads with deferred mode, runs the test, then writes and reloads
4. **WriteFromImmediate**: Loads with immediate mode, runs the test, then writes and reloads

This pattern ensures that Mono.Cecil's functionality works correctly in both reading modes and survives round-trip serialization [Test/Mono.Cecil.Tests/BaseTestFixture.cs:141-157]().

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:288-398]()

### Test Case Types

The testing infrastructure supports three primary test case types:

| Test Case Type | Purpose | Source Location |
|---|---|---|
| `ModuleTestCase` | Tests using pre-compiled assembly resources | [Test/Mono.Cecil.Tests/BaseTestFixture.cs:234-248]() |
| `CSharpTestCase` | Tests using C# source files compiled at test time | [Test/Mono.Cecil.Tests/BaseTestFixture.cs:250-267]() |
| `ILTestCase` | Tests using IL source files compiled at test time | [Test/Mono.Cecil.Tests/BaseTestFixture.cs:269-286]() |

**Example Usage Pattern**:
```csharp
TestModule("hello.exe", module => {
    Assert.AreEqual("hello.exe", module.Name);
    Assert.AreEqual(new Guid("C3BC2BD3-2576-4D00-A80E-465B5632415F"), module.Mvid);
});
```

Sources: [Test/Mono.Cecil.Tests/ModuleTests.cs:77-85]()

## Test Project Structure

The Mono.Cecil test suite is organized into multiple projects that test different aspects of the library:

```mermaid
graph TB
    subgraph "Core Tests"
        MainTests["Mono.Cecil.Tests<br/>Core library tests"]
    end
    
    subgraph "Extension Tests"
        RocksTests["Mono.Cecil.Rocks.Tests<br/>Extension method tests"]
    end
    
    subgraph "Symbol Tests"
        PdbTests["Mono.Cecil.Pdb.Tests<br/>Windows PDB tests"]
        MdbTests["Mono.Cecil.Mdb.Tests<br/>Mono MDB tests"]
    end
    
    subgraph "Dependencies"
        Cecil["Mono.Cecil"]
        Rocks["Mono.Cecil.Rocks"]
        Pdb["Mono.Cecil.Pdb"]
        Mdb["Mono.Cecil.Mdb"]
    end
    
    MainTests --> Cecil
    RocksTests --> Cecil
    RocksTests --> MainTests
    RocksTests --> Rocks
    PdbTests --> Cecil
    PdbTests --> MainTests
    PdbTests --> Pdb
    MdbTests --> Cecil
    MdbTests --> MainTests
    MdbTests --> Mdb
```

### Test Project Configuration

All test projects share common configuration through `Mono.Cecil.Tests.props`:

- **Testing Framework**: NUnit 3.14.0 with Microsoft.NET.Test.Sdk 17.9.0
- **Target Frameworks**: .NET 8.0 and .NET Framework 4.0
- **Test Adapter**: NUnit3TestAdapter 4.5.0

The main test project includes additional dependencies for C# compilation on .NET 8.0 [Test/Mono.Cecil.Tests.csproj:6-10]().

Sources: [Test/Mono.Cecil.Tests.csproj:1-29](), [Mono.Cecil.Tests.props:1-16](), [rocks/Test/Mono.Cecil.Rocks.Tests.csproj:1-23](), [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj:1-23](), [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj:1-23]()

## Development Practices

### Build Configuration

The project uses a centralized build configuration system through `Directory.Build.props`:

**Key Build Settings**:
- Assembly signing with `cecil.snk` key file
- Conditional compilation symbols for .NET Core (`NET_CORE`)
- Public signing on non-Windows platforms
- Source link integration for debugging

**Multi-targeting Support**:
- .NET 8.0 for modern development
- .NET Framework 4.0 for legacy compatibility
- Conditional package references based on target framework

Sources: [Directory.Build.props:1-31]()

### Resource Management

Tests rely heavily on pre-compiled test assemblies and source files stored in the `Resources` directory. The `BaseTestFixture` provides utilities to locate and access these resources:

```csharp
// Access pre-compiled assembly
var module = GetResourceModule("hello.exe");

// Compile C# source at test time  
TestCSharp("CustomAttributes.cs", module => { /* test logic */ });

// Compile IL source at test time
TestIL("generics.il", module => { /* test logic */ });
```

The resource location system automatically finds the `Resources` directory relative to the test source file [Test/Mono.Cecil.Tests/BaseTestFixture.cs:101-111]().

### Test Verification

Tests can optionally verify generated assemblies using the `CompilationService.Verify()` method, which ensures the output is valid .NET metadata [Test/Mono.Cecil.Tests/BaseTestFixture.cs:374-375]().

### Symbol Provider Testing

The framework supports testing with different symbol providers for debug information:

```csharp
TestModule("assembly.dll", module => { /* test */ }, 
    symbolReaderProvider: typeof(PdbReaderProvider),
    symbolWriterProvider: typeof(PdbWriterProvider));
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:126-139]()

## Test Examples

### Module Information Testing

A typical test verifies basic module properties:

```csharp
[Test]
public void ModuleInformation()
{
    TestModule("hello.exe", module => {
        Assert.IsNotNull(module);
        Assert.AreEqual("hello.exe", module.Name);
        Assert.AreEqual(new Guid("C3BC2BD3-2576-4D00-A80E-465B5632415F"), module.Mvid);
    });
}
```

Sources: [Test/Mono.Cecil.Tests/ModuleTests.cs:77-85]()

### Resolution Testing

Tests frequently verify that type and member resolution works correctly across assembly boundaries:

```csharp
[Test]
public void StringEmpty()
{
    var string_empty = GetReference<Func<string>, FieldReference>(() => string.Empty);
    var definition = string_empty.Resolve();
    
    Assert.IsNotNull(definition);
    Assert.AreEqual("System.String System.String::Empty", definition.FullName);
}
```

Sources: [Test/Mono.Cecil.Tests/ResolveTests.cs:17-31]()

### Roundtrip Testing

The framework supports testing debug information roundtrips:

```csharp
protected static ModuleDefinition RoundtripModule(ModuleDefinition module, RoundtripType roundtripType)
{
    // Write module with debug symbols
    module.Write(file, new WriterParameters {
        SymbolWriterProvider = symbolWriterProvider,
    });
    
    // Read back with debug symbols  
    return ModuleDefinition.ReadModule(file, new ReaderParameters {
        SymbolReaderProvider = symbolReaderProvider,
        InMemory = true
    });
}
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:165-205]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Directory.Build.props](Directory.Build.props)
- [Mono.Cecil.Tests.props](Mono.Cecil.Tests.props)
- [Mono.Cecil/ExportedType.cs](Mono.Cecil/ExportedType.cs)
- [Test/Mono.Cecil.Tests.csproj](Test/Mono.Cecil.Tests.csproj)
- [Test/Mono.Cecil.Tests/BaseTestFixture.cs](Test/Mono.Cecil.Tests/BaseTestFixture.cs)
- [Test/Mono.Cecil.Tests/ModuleTests.cs](Test/Mono.Cecil.Tests/ModuleTests.cs)
- [Test/Mono.Cecil.Tests/ResolveTests.cs](Test/Mono.Cecil.Tests/ResolveTests.cs)
- [Test/Resources/assemblies/TypeForwarderLoop1.dll](Test/Resources/assemblies/TypeForwarderLoop1.dll)
- [Test/Resources/assemblies/TypeForwarderLoop2.dll](Test/Resources/assemblies/TypeForwarderLoop2.dll)
- [rocks/Test/Mono.Cecil.Rocks.Tests.csproj](rocks/Test/Mono.Cecil.Rocks.Tests.csproj)
- [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj](symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj)
- [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj](symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj)

</details>



The Test Infrastructure provides a comprehensive framework for testing Mono.Cecil's assembly manipulation capabilities. It enables automated testing across different reading modes, symbol formats, and platform configurations through a unified test execution system built around the `BaseTestFixture` class.

This document covers the test framework architecture, test execution patterns, and resource management. For examples of how to write specific tests using this infrastructure, see [Testing Examples](#6.2).

## Core Architecture

The test infrastructure is built around three main components: the `BaseTestFixture` base class, a hierarchy of `TestCase` classes for different test scenarios, and the `TestRunner` that executes tests in multiple modes.

### BaseTestFixture Class Hierarchy

```mermaid
classDiagram
    class BaseTestFixture {
        <<abstract>>
        +GetResourceModule(name) ModuleDefinition
        +GetAssemblyResourcePath(name) string
        +GetCSharpResourcePath(name) string
        +GetILResourcePath(name) string
        +TestModule(file, test, verify, readOnly)
        +TestCSharp(file, test, verify, readOnly)
        +TestIL(file, test, verify, readOnly)
        +AssertCode(expected, method)
        +RoundtripModule(module, roundtripType) ModuleDefinition
        +IgnoreOnMono()
        +IgnoreOnCoreClr()
        +OnlyOnWindows()
    }
    
    class TestCase {
        <<abstract>>
        +Test Action~ModuleDefinition~
        +Verify bool
        +ReadOnly bool
        +SymbolReaderProvider Type
        +SymbolWriterProvider Type
        +AssemblyResolver IAssemblyResolver
        +ModuleLocation string
    }
    
    class ModuleTestCase {
        +Module string
        +ModuleLocation string
    }
    
    class CSharpTestCase {
        +File string
        +ModuleLocation string
    }
    
    class ILTestCase {
        +File string
        +ModuleLocation string
    }
    
    class TestRunner {
        -test_case TestCase
        -type TestCaseType
        -test_module ModuleDefinition
        -test_resolver DefaultAssemblyResolver
        +RunTest()
        +GetModule() ModuleDefinition
        +RoundTrip(location, parameters, folder) ModuleDefinition
    }
    
    BaseTestFixture --> TestCase : creates
    TestCase <|-- ModuleTestCase
    TestCase <|-- CSharpTestCase
    TestCase <|-- ILTestCase
    TestRunner --> TestCase : executes
```

**Sources:** [Test/Mono.Cecil.Tests/BaseTestFixture.cs:25-406]()

### Test Execution Framework

The framework executes each test in multiple modes to ensure Mono.Cecil works correctly across different scenarios:

```mermaid
flowchart TD
    Start["Test Method Called"] --> CreateCase["Create TestCase"]
    CreateCase --> RunDeferred["TestRunner(ReadDeferred)"]
    CreateCase --> RunImmediate["TestRunner(ReadImmediate)"]
    
    RunDeferred --> DeferredRead["Load with ReadingMode.Deferred"]
    RunImmediate --> ImmediateRead["Load with ReadingMode.Immediate"]
    
    DeferredRead --> ExecuteTest1["Execute Test Action"]
    ImmediateRead --> ExecuteTest2["Execute Test Action"]
    
    ExecuteTest1 --> CheckReadOnly1{"ReadOnly?"}
    ExecuteTest2 --> CheckReadOnly2{"ReadOnly?"}
    
    CheckReadOnly1 -->|No| WriteFromDeferred["TestRunner(WriteFromDeferred)"]
    CheckReadOnly2 -->|No| WriteFromImmediate["TestRunner(WriteFromImmediate)"]
    
    WriteFromDeferred --> RoundTrip1["Load → Test → Write → Verify → Load"]
    WriteFromImmediate --> RoundTrip2["Load → Test → Write → Verify → Load"]
    
    CheckReadOnly1 -->|Yes| End
    CheckReadOnly2 -->|Yes| End
    RoundTrip1 --> End
    RoundTrip2 --> End["All Tests Complete"]
```

**Sources:** [Test/Mono.Cecil.Tests/BaseTestFixture.cs:141-157](), [Test/Mono.Cecil.Tests/BaseTestFixture.cs:380-388]()

## Test Case Types and Execution Modes

The framework supports different test case types and execution modes to provide comprehensive coverage:

| Test Case Type | Source Material | Module Location |
|----------------|----------------|-----------------|
| `ModuleTestCase` | Pre-built assembly | `Resources/assemblies/{name}` |
| `CSharpTestCase` | C# source file | Compiled from `Resources/cs/{name}` |
| `ILTestCase` | IL source file | Compiled from `Resources/il/{name}` |

| Execution Mode | Description | Purpose |
|----------------|-------------|---------|
| `ReadImmediate` | Load all metadata immediately | Test immediate loading |
| `ReadDeferred` | Load metadata on-demand | Test deferred loading |
| `WriteFromImmediate` | Load immediate → modify → write → verify | Test write after immediate read |
| `WriteFromDeferred` | Load deferred → modify → write → verify | Test write after deferred read |

**Sources:** [Test/Mono.Cecil.Tests/BaseTestFixture.cs:234-286](), [Test/Mono.Cecil.Tests/BaseTestFixture.cs:400-405]()

## Resource Management System

The test infrastructure provides a comprehensive resource management system for locating and loading test assemblies:

```mermaid
flowchart LR
    TestMethod["Test Method"] --> CallerFilePath["[CallerFilePath] Attribute"]
    CallerFilePath --> FindResources["FindResourcesDirectory()"]
    FindResources --> ResourcesDir["Resources Directory"]
    
    ResourcesDir --> Assemblies["assemblies/"]
    ResourcesDir --> CSharp["cs/"]
    ResourcesDir --> IL["il/"]
    
    Assemblies --> GetAssemblyPath["GetAssemblyResourcePath()"]
    CSharp --> GetCSharpPath["GetCSharpResourcePath()"]
    IL --> GetILPath["GetILResourcePath()"]
    
    GetAssemblyPath --> LoadModule["GetResourceModule()"]
    GetCSharpPath --> Compile1["CompilationService.CompileResource()"]
    GetILPath --> Compile2["CompilationService.CompileResource()"]
    
    Compile1 --> LoadModule
    Compile2 --> LoadModule
    
    LoadModule --> ModuleDefinition["ModuleDefinition"]
```

### Resource Path Resolution Methods

The framework provides several methods for resolving resource paths using the `[CallerFilePath]` attribute to automatically determine the correct resource directory:

- `GetAssemblyResourcePath(name)` - Returns path to pre-built assembly in `Resources/assemblies/`
- `GetCSharpResourcePath(name)` - Returns path to C# source in `Resources/cs/`
- `GetILResourcePath(name)` - Returns path to IL source in `Resources/il/`
- `GetResourceModule(name)` - Loads a module from the assemblies directory
- `GetResourceStream(name)` - Opens a file stream to a resource assembly

**Sources:** [Test/Mono.Cecil.Tests/BaseTestFixture.cs:45-83](), [Test/Mono.Cecil.Tests/BaseTestFixture.cs:101-111]()

## Platform and Symbol Format Support

The test infrastructure includes platform detection and symbol format support to enable comprehensive testing across different environments:

### Platform Detection Methods

```csharp
// Skip tests on specific platforms
IgnoreOnMono()      // Skip on Mono runtime
IgnoreOnCoreClr()   // Skip on .NET Core runtime  
OnlyOnWindows()     // Run only on Windows
```

### Symbol Format Roundtrip Testing

The framework supports roundtrip testing with different debug symbol formats:

```mermaid
graph TD
    Module["ModuleDefinition"] --> RoundtripType{"RoundtripType"}
    RoundtripType -->|None| Return["Return Original Module"]
    RoundtripType -->|Pdb| PdbWriter["PdbWriterProvider"]
    RoundtripType -->|PortablePdb| PortableWriter["PortablePdbWriterProvider"]
    
    PdbWriter --> WriteWithSymbols["Write with Symbols"]
    PortableWriter --> WriteWithSymbols
    
    WriteWithSymbols --> TempFile["Temporary File"]
    TempFile --> ReadBack["Read with Symbol Reader"]
    ReadBack --> NewModule["New ModuleDefinition"]
```

**Sources:** [Test/Mono.Cecil.Tests/BaseTestFixture.cs:27-43](), [Test/Mono.Cecil.Tests/BaseTestFixture.cs:165-205]()

## Test Project Structure

The test infrastructure is organized across multiple projects to test different components of Mono.Cecil:

```mermaid
graph TD
    MainTests["Mono.Cecil.Tests"] --> CoreCecil["Mono.Cecil.csproj"]
    MainTests --> MdbProject["Mono.Cecil.Mdb.csproj"]
    MainTests --> PdbProject["Mono.Cecil.Pdb.csproj"]
    
    RocksTests["Mono.Cecil.Rocks.Tests"] --> MainTests
    RocksTests --> RocksProject["Mono.Cecil.Rocks.csproj"]
    
    PdbTests["Mono.Cecil.Pdb.Tests"] --> MainTests
    PdbTests --> PdbProject
    
    MdbTests["Mono.Cecil.Mdb.Tests"] --> MainTests
    MdbTests --> MdbProject
    
    TestProps["Mono.Cecil.Tests.props"] --> NUnit["NUnit 3.14.0"]
    TestProps --> TestSdk["Microsoft.NET.Test.Sdk 17.9.0"]
    TestProps --> TestAdapter["NUnit3TestAdapter 4.5.0"]
    
    MainTests --> TestProps
    RocksTests --> TestProps
    PdbTests --> TestProps
    MdbTests --> TestProps
```

### Project Configuration

All test projects share common configuration through `Mono.Cecil.Tests.props`:

- **Target Frameworks**: `net8.0` and `net40` for multi-framework testing
- **Test Framework**: NUnit 3.14.0 with appropriate test adapters
- **Resource Inclusion**: All projects include `Resources/**/*` as content files

The main test project (`Mono.Cecil.Tests`) includes additional dependencies for C# compilation testing:
- **Microsoft.CodeAnalysis.CSharp 2.10.0** (net8.0 only) - For compiling C# test resources

**Sources:** [Test/Mono.Cecil.Tests.csproj:1-29](), [Mono.Cecil.Tests.props:1-16](), [rocks/Test/Mono.Cecil.Rocks.Tests.csproj:1-23](), [symbols/pdb/Test/Mono.Cecil.Pdb.Tests.csproj:1-23](), [symbols/mdb/Test/Mono.Cecil.Mdb.Tests.csproj:1-23]()

## Build Configuration Integration

The test infrastructure integrates with the overall build system through shared properties and configurations:

- **Assembly Signing**: All test projects use the shared `cecil.snk` key file
- **Framework Detection**: Conditional compilation symbols (`NET_CORE`) for platform-specific code
- **Default Items**: Disabled to provide explicit control over included files
- **Source Linking**: GitHub source linking enabled for debugging support

**Sources:** [Directory.Build.props:1-31]()

---

# Page: Testing Examples

# Testing Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Mono.Cecil/ExportedType.cs](Mono.Cecil/ExportedType.cs)
- [Test/Mono.Cecil.Tests/BaseTestFixture.cs](Test/Mono.Cecil.Tests/BaseTestFixture.cs)
- [Test/Mono.Cecil.Tests/CompilationService.cs](Test/Mono.Cecil.Tests/CompilationService.cs)
- [Test/Mono.Cecil.Tests/CustomAttributesTests.cs](Test/Mono.Cecil.Tests/CustomAttributesTests.cs)
- [Test/Mono.Cecil.Tests/ModuleTests.cs](Test/Mono.Cecil.Tests/ModuleTests.cs)
- [Test/Mono.Cecil.Tests/ResolveTests.cs](Test/Mono.Cecil.Tests/ResolveTests.cs)
- [Test/Resources/assemblies/GenericAttributes.dll](Test/Resources/assemblies/GenericAttributes.dll)
- [Test/Resources/assemblies/GenericParameterConstraintAttributes.dll](Test/Resources/assemblies/GenericParameterConstraintAttributes.dll)
- [Test/Resources/assemblies/TypeForwarderLoop1.dll](Test/Resources/assemblies/TypeForwarderLoop1.dll)
- [Test/Resources/assemblies/TypeForwarderLoop2.dll](Test/Resources/assemblies/TypeForwarderLoop2.dll)
- [Test/Resources/cs/CustomAttributes.cs](Test/Resources/cs/CustomAttributes.cs)
- [Test/Resources/il/ca-empty-blob.il](Test/Resources/il/ca-empty-blob.il)
- [Test/Resources/il/types.il](Test/Resources/il/types.il)

</details>



This document provides concrete examples of how to test Mono.Cecil functionality, using custom attributes as a comprehensive case study. It demonstrates the testing patterns, infrastructure, and common scenarios used throughout the Mono.Cecil test suite.

For information about the overall test infrastructure and framework design, see [Test Infrastructure](#6.1).

## Testing Infrastructure Overview

The Mono.Cecil test suite uses a structured approach for testing assembly manipulation functionality. Tests are organized around specific feature areas and use a common base infrastructure.

```mermaid
graph TB
    subgraph "Test Infrastructure"
        BaseTestFixture["BaseTestFixture<br/>Base class for all tests"]
        TestRunner["TestRunner<br/>Executes test scenarios"]
        CompilationService["CompilationService<br/>Compiles test sources"]
    end
    
    subgraph "Test Sources"
        CSharpSource["C# Source Files<br/>Test/Resources/cs/"]
        ILSource["IL Source Files<br/>Test/Resources/il/"]
        PrecompiledAssemblies["Precompiled Assemblies<br/>Test/Resources/assemblies/"]
    end
    
    subgraph "Test Execution Modes"
        ReadImmediate["ReadImmediate<br/>Load all metadata"]
        ReadDeferred["ReadDeferred<br/>Load on demand"]
        WriteFromImmediate["WriteFromImmediate<br/>Roundtrip test"]
        WriteFromDeferred["WriteFromDeferred<br/>Roundtrip test"]
    end
    
    BaseTestFixture --> TestRunner
    TestRunner --> CompilationService
    CompilationService --> CSharpSource
    CompilationService --> ILSource
    BaseTestFixture --> PrecompiledAssemblies
    
    TestRunner --> ReadImmediate
    TestRunner --> ReadDeferred
    TestRunner --> WriteFromImmediate
    TestRunner --> WriteFromDeferred
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:25-406]()

## Core Testing Patterns

### Test Method Structure

The most common testing pattern uses helper methods that handle compilation and multiple execution modes:

```mermaid
flowchart TD
    TestMethod["Test Method<br/>e.g., StringArgumentOnType()"]
    TestCSharp["TestCSharp()<br/>Compile C# source"]
    TestModule["TestModule()<br/>Use precompiled assembly"]
    TestIL["TestIL()<br/>Compile IL source"]
    
    TestMethod --> TestCSharp
    TestMethod --> TestModule
    TestMethod --> TestIL
    
    TestCSharp --> CompileAndRun["Compile source and run test<br/>in all execution modes"]
    TestModule --> RunWithAssembly["Load assembly and run test<br/>in all execution modes"]
    TestIL --> CompileILAndRun["Compile IL and run test<br/>in all execution modes"]
    
    CompileAndRun --> TestAction["Lambda with assertions<br/>module => { ... }"]
    RunWithAssembly --> TestAction
    CompileILAndRun --> TestAction
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:131-139](), [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:18-36]()

### Custom Attribute Testing Example

A typical custom attribute test demonstrates how to verify attribute parsing and value extraction:

```mermaid
graph LR
    subgraph "Test Source"
        CustomAttributesCS["CustomAttributes.cs<br/>[Foo(\"bar\")]<br/>class Hamster {}"]
    end
    
    subgraph "Test Execution"
        GetType["module.GetType(\"Hamster\")"]
        GetAttribute["GetAttribute(hamster, \"Foo\")"]
        AssertArguments["AssertArgument(\"bar\", <br/>attribute.ConstructorArguments[0])"]
    end
    
    subgraph "Verification Points"
        HasAttributes["Assert.IsTrue(hasCustomAttributes)"]
        AttributeCount["Assert.AreEqual(1, customAttributes.Count)"]
        ConstructorName["Assert.AreEqual(\"System.Void FooAttribute::.ctor(System.String)\")"]
        ArgumentValue["Assert argument value and type"]
    end
    
    CustomAttributesCS --> GetType
    GetType --> GetAttribute
    GetAttribute --> AssertArguments
    
    GetType --> HasAttributes
    GetAttribute --> AttributeCount
    GetAttribute --> ConstructorName
    AssertArguments --> ArgumentValue
```

Sources: [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:18-36](), [Test/Resources/cs/CustomAttributes.cs:97-99]()

## Testing Different Attribute Scenarios

### Primitive Type Arguments

The test suite covers various primitive types as custom attribute constructor arguments:

```mermaid
graph TB
    subgraph "Primitive Type Tests"
        StringTest["StringArgumentOnType<br/>Tests string values"]
        NullStringTest["NullString<br/>Tests null string values"]
        Primitives1Test["Primitives1<br/>Tests sbyte, byte, bool, ushort, short, char"]
        Primitives2Test["Primitives2<br/>Tests int, uint, float, long, ulong, double"]
    end
    
    subgraph "Test Source Examples"
        StringExample["[Foo(\"bar\")]<br/>class Hamster"]
        NullExample["[Foo((string) null)]<br/>class Dentist"]
        Primitives1Example["[Foo(-12, 242, true, false, 4242, -1983, 'c')]<br/>class Steven"]
        Primitives2Example["[Foo(-100000, 200000, 12.12f, long.MaxValue, ulong.MaxValue, 64.646464)]<br/>class Seagull"]
    end
    
    StringTest --> StringExample
    NullStringTest --> NullExample
    Primitives1Test --> Primitives1Example
    Primitives2Test --> Primitives2Example
    
    subgraph "Assertion Methods"
        AssertArgument["AssertArgument<T>(T value, CustomAttributeArgument argument)"]
        AssertCustomAttributeArgument["AssertCustomAttributeArgument(string expected, CustomAttributeArgument argument)"]
    end
    
    StringExample --> AssertArgument
    Primitives1Example --> AssertArgument
    Primitives2Example --> AssertCustomAttributeArgument
```

Sources: [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:52-86](), [Test/Resources/cs/CustomAttributes.cs:105-110]()

### Complex Type Scenarios

More sophisticated testing covers arrays, enums, and type references:

```mermaid
graph TD
    subgraph "Complex Attribute Tests"
        ArrayTest["CharArray<br/>Tests array arguments"]
        EnumTest["TypeDefinitionEnum<br/>Tests enum values"]
        TypeOfTest["TypeOfTypeDefinition<br/>Tests Type arguments"]
        BoxedTest["BoxedArguments<br/>Tests object boxing"]
    end
    
    subgraph "Source Examples"
        ArraySource["[Foo(new char[] { 'c', 'e', 'c', 'i', 'l' })]"]
        EnumSource["[Foo(Bingo.Fuel)]"]
        TypeOfSource["[Foo(typeof(Bingo))]"]
        BoxedSource["[Foo(\"2\", 2)]"]
    end
    
    subgraph "Verification Techniques"
        ArrayVerification["Verify array element type<br/>and individual elements"]
        EnumVerification["Check enum underlying value<br/>and type name"]
        TypeVerification["Verify TypeDefinition<br/>or TypeReference"]
        BoxedVerification["Check boxed object types<br/>and values"]
    end
    
    ArrayTest --> ArraySource
    EnumTest --> EnumSource
    TypeOfTest --> TypeOfSource
    BoxedTest --> BoxedSource
    
    ArraySource --> ArrayVerification
    EnumSource --> EnumVerification
    TypeOfSource --> TypeVerification
    BoxedSource --> BoxedVerification
```

Sources: [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:102-124](), [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:197-210](), [Test/Resources/cs/CustomAttributes.cs:113-115]()

## Helper Methods and Utilities

### Attribute Retrieval and Assertion

The test suite provides standardized helper methods for working with custom attributes:

```mermaid
classDiagram
    class TestHelpers {
        +GetAttribute(ICustomAttributeProvider owner, string type) CustomAttribute
        +AssertArgument~T~(T value, CustomAttributeArgument argument)
        +AssertCustomAttributeArgument(string expected, CustomAttributeArgument argument)
        +PrettyPrint(CustomAttribute attribute) string
        +PrettyPrintValue(object value, StringBuilder signature)
    }
    
    class CustomAttributeArgument {
        +TypeReference Type
        +object Value
    }
    
    class CustomAttributeNamedArgument {
        +string Name
        +CustomAttributeArgument Argument
    }
    
    TestHelpers --> CustomAttributeArgument
    TestHelpers --> CustomAttributeNamedArgument
```

Sources: [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:825-850](), [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:830-839]()

### Pretty Printing for Debugging

The test infrastructure includes sophisticated formatting for debugging attribute values:

The `PrettyPrint` method generates human-readable representations of custom attributes:
- Constructor arguments: `.ctor ((Type:value), (Type:value))`
- Array arguments: `{(Type:value), (Type:value)}`
- Nested objects: `(Object:(InnerType:value))`

Sources: [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:740-823]()

## Roundtrip Testing

### Multiple Execution Modes

Every test automatically runs in four different modes to ensure robustness:

```mermaid
graph TB
    subgraph "Test Execution Pipeline"
        TestMethod["Test Method Call"]
        
        TestMethod --> ReadImmediate["ReadImmediate<br/>Load all metadata immediately"]
        TestMethod --> ReadDeferred["ReadDeferred<br/>Load metadata on demand"]
        TestMethod --> WriteFromImmediate["WriteFromImmediate<br/>Read immediate → Write → Read"]
        TestMethod --> WriteFromDeferred["WriteFromDeferred<br/>Read deferred → Write → Read"]
    end
    
    subgraph "Validation Points"
        ReadImmediate --> DirectValidation["Direct metadata access"]
        ReadDeferred --> LazyValidation["On-demand metadata access"]
        WriteFromImmediate --> RoundtripValidation1["Serialization fidelity check"]
        WriteFromDeferred --> RoundtripValidation2["Serialization fidelity check"]
    end
    
    subgraph "TestRunner Modes"
        TestCaseTypeEnum["TestCaseType enum<br/>ReadImmediate<br/>ReadDeferred<br/>WriteFromImmediate<br/>WriteFromDeferred"]
    end
    
    ReadImmediate --> TestCaseTypeEnum
    ReadDeferred --> TestCaseTypeEnum
    WriteFromImmediate --> TestCaseTypeEnum
    WriteFromDeferred --> TestCaseTypeEnum
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:141-157](), [Test/Mono.Cecil.Tests/BaseTestFixture.cs:400-405]()

## Platform-Specific Testing

### Conditional Test Execution

The test suite handles platform differences through conditional execution:

```mermaid
graph LR
    subgraph "Platform Detection"
        Platform["Platform class<br/>OnMono, OnCoreClr, OnWindows"]
    end
    
    subgraph "Conditional Methods"
        IgnoreOnMono["IgnoreOnMono()<br/>Skip Mono-specific issues"]
        OnlyOnWindows["OnlyOnWindows()<br/>Windows-only features"]
        IgnoreOnCoreClr["IgnoreOnCoreClr()<br/>Skip CoreCLR issues"]
    end
    
    subgraph "Test Examples"
        NativePdbTest["Native PDB tests<br/>Windows + !Mono only"]
        NetModuleTest["Multi-module assemblies<br/>Skip on CoreCLR"]
        ILAsmTest["IL assembler tests<br/>Platform-specific tools"]
    end
    
    Platform --> IgnoreOnMono
    Platform --> OnlyOnWindows
    Platform --> IgnoreOnCoreClr
    
    OnlyOnWindows --> NativePdbTest
    IgnoreOnCoreClr --> NetModuleTest
    Platform --> ILAsmTest
```

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:27-43](), [Test/Mono.Cecil.Tests/CompilationService.cs:29-45]()

## Resource Management

### Test File Organization

Test resources are organized by type and automatically compiled as needed:

| Directory | Content Type | Usage |
|-----------|--------------|--------|
| `Test/Resources/cs/` | C# source files | Compiled by test framework |
| `Test/Resources/il/` | IL source files | Assembled by ilasm |
| `Test/Resources/assemblies/` | Pre-built assemblies | Direct loading |

The compilation service caches results and only recompiles when source files change.

Sources: [Test/Mono.Cecil.Tests/BaseTestFixture.cs:45-63](), [Test/Mono.Cecil.Tests/CompilationService.cs:58-126]()

## Best Practices for Writing Tests

### Assertion Patterns

1. **Type Safety**: Use generic `AssertArgument<T>()` methods when possible
2. **Human Readable**: Use `PrettyPrint()` for complex attribute debugging
3. **Null Handling**: Explicitly test null values in attributes
4. **Platform Awareness**: Use conditional execution for platform-specific features

### Test Structure Guidelines

1. **Descriptive Names**: Test method names should describe the scenario being tested
2. **Single Responsibility**: Each test should focus on one specific attribute scenario
3. **Source File Reuse**: Share test source files across multiple test methods when appropriate
4. **Helper Method Usage**: Leverage existing assertion helpers rather than writing custom validation

Sources: [Test/Mono.Cecil.Tests/CustomAttributesTests.cs:18-851]()