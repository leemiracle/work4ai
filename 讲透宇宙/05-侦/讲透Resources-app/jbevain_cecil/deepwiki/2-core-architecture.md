<!-- source: DeepWiki mcp.deepwiki.com · repo jbevain/cecil · page 2 Core Architecture · fetched 2026-11-16 -->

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

