<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/AsmResolver · page 4 Working with .NET Assemblies · fetched 2026-11-16 -->

# Working with .NET Assemblies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/AssemblyDefinition.cs](src/AsmResolver.DotNet/AssemblyDefinition.cs)
- [src/AsmResolver.DotNet/AssemblyDescriptor.cs](src/AsmResolver.DotNet/AssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/AssemblyReference.cs](src/AsmResolver.DotNet/AssemblyReference.cs)
- [src/AsmResolver.DotNet/AssemblyResolverBase.cs](src/AsmResolver.DotNet/AssemblyResolverBase.cs)
- [src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs](src/AsmResolver.DotNet/Bundles/BundleAssemblyResolver.cs)
- [src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetCoreAssemblyResolver.cs)
- [src/AsmResolver.DotNet/DotNetCorePathProvider.cs](src/AsmResolver.DotNet/DotNetCorePathProvider.cs)
- [src/AsmResolver.DotNet/IAssemblyResolver.cs](src/AsmResolver.DotNet/IAssemblyResolver.cs)
- [src/AsmResolver.DotNet/ModuleDefinition.cs](src/AsmResolver.DotNet/ModuleDefinition.cs)
- [src/AsmResolver.DotNet/MonoPathProvider.cs](src/AsmResolver.DotNet/MonoPathProvider.cs)
- [src/AsmResolver.DotNet/NativeMethods.cs](src/AsmResolver.DotNet/NativeMethods.cs)
- [src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs](src/AsmResolver.DotNet/ReflectionAssemblyDescriptor.cs)
- [src/AsmResolver.DotNet/RuntimeContext.cs](src/AsmResolver.DotNet/RuntimeContext.cs)
- [src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs](src/AsmResolver.DotNet/Serialized/CachedSerializedMemberFactory.cs)
- [src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs](src/AsmResolver.DotNet/Serialized/INetModuleResolver.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderParameters.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedAssemblyDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.Metadata.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs)
- [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs](src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs)
- [test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs](test/AsmResolver.Benchmarks/TypeResolutionBenchmark.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs](test/AsmResolver.DotNet.Tests/AssemblyDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs](test/AsmResolver.DotNet.Tests/AssemblyReferenceTest.cs)
- [test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs](test/AsmResolver.DotNet.Tests/AssemblyResolverTest.cs)
- [test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs](test/AsmResolver.DotNet.Tests/ModuleDefinitionTest.cs)
- [test/AsmResolver.DotNet.Tests/Resources/Manifest.exe](test/AsmResolver.DotNet.Tests/Resources/Manifest.exe)
- [test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule](test/AsmResolver.DotNet.Tests/Resources/MyModel.netmodule)
- [test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs](test/AsmResolver.DotNet.Tests/RuntimeContextTest.cs)
- [test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs](test/AsmResolver.DotNet.Tests/TypeDefinitionTest.cs)

</details>



This page provides a high-level overview of working with .NET assemblies and modules at the `AsmResolver.DotNet` layer. It covers the object model, loading mechanisms, and basic navigation of metadata members.

For information about working with the underlying PE file format (headers, sections, and raw data), see [Working with PE Files](#3).

## Assembly Structure in AsmResolver

.NET assemblies in AsmResolver are represented by a hierarchical object model that mirrors the structure of .NET metadata. The root of this model is typically an `AssemblyDefinition` or `ModuleDefinition`.

Title: .NET Metadata Object Hierarchy
```mermaid
classDiagram
    AssemblyDefinition *-- "1..*" ModuleDefinition : contains
    ModuleDefinition *-- "many" TypeDefinition : defines
    ModuleDefinition *-- "many" AssemblyReference : references
    TypeDefinition *-- "many" MethodDefinition : contains
    TypeDefinition *-- "many" FieldDefinition : contains
    TypeDefinition *-- "many" PropertyDefinition : contains
    TypeDefinition *-- "many" EventDefinition : contains
    TypeDefinition *-- "many" TypeDefinition : contains nested types
    
    class AssemblyDefinition["AssemblyDefinition"] {
        +string Name
        +Version Version
        +ModuleDefinition ManifestModule
        +IList~ModuleDefinition~ Modules
        +Write(string path)
    }
    
    class ModuleDefinition["ModuleDefinition"] {
        +string Name
        +Guid Mvid
        +IList~TypeDefinition~ TopLevelTypes
        +IList~AssemblyReference~ AssemblyReferences
        +LookupMember(MetadataToken token)
    }
    
    class TypeDefinition["TypeDefinition"] {
        +string Name
        +string Namespace
        +string FullName
        +IList~MethodDefinition~ Methods
        +IList~FieldDefinition~ Fields
    }
    
    class MethodDefinition["MethodDefinition"] {
        +string Name
        +MethodSignature Signature
        +MethodBody MethodBody
    }
```
Sources: [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-26](), [src/AsmResolver.DotNet/ModuleDefinition.cs:28-46](), [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:78-89]()

## Loading Assemblies and Modules

AsmResolver provides several entry points for reading .NET binaries. The library supports loading from files, streams, byte arrays, or existing `PEImage` objects.

Title: Loading Entry Points
```mermaid
flowchart LR
    File["File Path"] -->|FromFile| ModDef["ModuleDefinition"]
    Bytes["byte[]"] -->|FromBytes| ModDef
    Stream["Stream"] -->|FromStream| ModDef
    PEImg["PEImage"] -->|FromImage| ModDef
    
    ModDef -->|Assembly| AsmDef["AssemblyDefinition"]
    
    subgraph "Code Entities"
    ModDef
    AsmDef
    end
```

### Module and Assembly Loading
While `AssemblyDefinition` represents the logical assembly, most metadata is contained within `ModuleDefinition`. In most single-module assemblies, these are often accessed interchangeably.

*   **AssemblyDefinition**: Use this when you need to manage assembly-level metadata like versions, public keys, or multi-module manifests. [src/AsmResolver.DotNet/AssemblyDefinition.cs:40-141]()
*   **ModuleDefinition**: Use this for inspecting types, methods, and CIL code. [src/AsmResolver.DotNet/ModuleDefinition.cs:59-158]()

For detailed information on loading, saving, and the `RuntimeContext`, see [Modules and Assemblies](#4.1).

## Navigating Metadata

Once a module is loaded, you can access its contents through various collections. AsmResolver uses lazy loading, meaning metadata is only read from the underlying binary when first accessed.

### Types and Members
The `ModuleDefinition.TopLevelTypes` collection contains all types defined at the root of the module. Each `TypeDefinition` then contains collections for its members.

*   **Types**: Accessible via `TopLevelTypes` and `NestedTypes`. [src/AsmResolver.DotNet/ModuleDefinition.cs:35-35]()
*   **Methods**: Accessible via `TypeDefinition.Methods`. [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs:133-134]()
*   **Fields**: Accessible via `TypeDefinition.Fields`. [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs:129-130]()

For details on member ownership, accessibility, and lazy loading, see [Types and Members](#4.2).

### Method Bodies and CIL
Methods that are not abstract or P/Invoke usually contain a `MethodBody`. In .NET, this is typically a `CilMethodBody` containing instructions, local variables, and exception handlers.

For details on reading and writing CIL, see [CIL Method Bodies](#4.3).

## Resolution and References

Modules rarely exist in isolation. They refer to other types and methods via references.

*   **AssemblyReference**: A reference to an external assembly (e.g., `mscorlib`). [src/AsmResolver.DotNet/AssemblyReference.cs:10-15]()
*   **TypeReference**: A reference to a type defined in another module or assembly.
*   **MemberReference**: A reference to a field or method in another type. [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs:110-116]()

### Assembly Resolution
AsmResolver includes a powerful resolution system to locate the physical files for these references. The `IAssemblyResolver` interface (and implementations like `DotNetCoreAssemblyResolver` or `DotNetFxAssemblyResolver`) handles probing directories and GACs. [src/AsmResolver.DotNet/AssemblyResolverBase.cs:13-14](), [src/AsmResolver.DotNet/RuntimeContext.cs:47-53]()

For more information on signatures and type names, see [Type Names and References](#4.5).

## Custom Attributes
Most metadata members in AsmResolver implement `IHasCustomAttribute`, allowing them to hold `CustomAttribute` objects. These attributes provide declarative information used by the runtime or compilers. [src/AsmResolver.DotNet/ModuleDefinition.cs:31-31](), [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs:36-38]()

For details on reading and constructing attributes, see [Custom Attributes](#4.4).

Sources:
- [src/AsmResolver.DotNet/AssemblyDefinition.cs:20-141]()
- [src/AsmResolver.DotNet/ModuleDefinition.cs:28-158]()
- [src/AsmResolver.DotNet/AssemblyReference.cs:10-173]()
- [src/AsmResolver.DotNet/AssemblyResolverBase.cs:13-115]()
- [src/AsmResolver.DotNet/RuntimeContext.cs:21-138]()
- [src/AsmResolver.DotNet/Serialized/SerializedModuleDefinition.cs:20-89]()
- [src/AsmResolver.DotNet/Serialized/SerializedTypeDefinition.cs:13-134]()
- [src/AsmResolver.DotNet/Serialized/SerializedMethodDefinition.cs:14-116]()

---

