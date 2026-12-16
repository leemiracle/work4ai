<!-- source: DeepWiki mcp.deepwiki.com · repo Washi1337/AsmResolver · page 5 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.MemberTree.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs)
- [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs](src/AsmResolver.DotNet/Builder/IDotNetDirectoryFactory.cs)
- [src/AsmResolver.DotNet/Builder/ITokenMapping.cs](src/AsmResolver.DotNet/Builder/ITokenMapping.cs)
- [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs](src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs)
- [src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs](src/AsmResolver.DotNet/Builder/MetadataBuilderFlags.cs)
- [src/AsmResolver.DotNet/Builder/TokenMapping.cs](src/AsmResolver.DotNet/Builder/TokenMapping.cs)
- [src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs](src/AsmResolver.DotNet/Cloning/AssignTokensClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/CallbackClonerListener.cs](src/AsmResolver.DotNet/Cloning/CallbackClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs](src/AsmResolver.DotNet/Cloning/CloneContextAwareReferenceImporter.cs)
- [src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs](src/AsmResolver.DotNet/Cloning/IMemberClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs](src/AsmResolver.DotNet/Cloning/InjectTypeClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs](src/AsmResolver.DotNet/Cloning/MemberCloneContext.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs](src/AsmResolver.DotNet/Cloning/MemberCloneResult.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Fields.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Methods.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.Semantics.cs)
- [src/AsmResolver.DotNet/Cloning/MemberCloner.cs](src/AsmResolver.DotNet/Cloning/MemberCloner.cs)
- [src/AsmResolver.DotNet/Cloning/MemberClonerListener.cs](src/AsmResolver.DotNet/Cloning/MemberClonerListener.cs)
- [src/AsmResolver.DotNet/Cloning/MemberClonerListenerList.cs](src/AsmResolver.DotNet/Cloning/MemberClonerListenerList.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs](src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodyBuildFlags.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs](src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs)
- [src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs](src/AsmResolver.DotNet/Code/Cil/CilOperandBuilder.cs)
- [src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/IMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs](src/AsmResolver.DotNet/Code/Cil/OriginalMetadataTokenProvider.cs)
- [src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs](src/AsmResolver.DotNet/Code/MethodBodySerializationContext.cs)
- [src/AsmResolver.DotNet/DotNetFxAssemblyResolver.cs](src/AsmResolver.DotNet/DotNetFxAssemblyResolver.cs)
- [src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs](src/AsmResolver.DotNet/Serialized/ModuleReaderContext.cs)
- [src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs](src/AsmResolver.DotNet/Signatures/ITypeCodedIndexProvider.cs)
- [test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs](test/AsmResolver.DotNet.Tests/Builder/ManagedPEImageBuilderTest.cs)
- [test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs](test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilInstructionExtensionsTest.cs)
- [test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs](test/AsmResolver.DotNet.Tests/Code/Cil/CilMethodBodyTest.cs)

</details>



The Advanced Features section of AsmResolver documents mechanisms for sophisticated metadata manipulation, assembly construction, and cross-module operations. This page provides a high-level overview of these capabilities, ranging from building PE files to cloning complex metadata structures.

## Building PE Files

AsmResolver provides a robust pipeline for transforming a high-level `ModuleDefinition` back into a valid PE file. This process involves the `ManagedPEImageBuilder`, which orchestrates the creation of .NET metadata tables, heap streams, and CIL method bodies.

```mermaid
flowchart TD
    Module["ModuleDefinition"] --> Builder["ManagedPEImageBuilder"]
    Builder --> Factory["IDotNetDirectoryFactory"]
    Factory --> Buffer["DotNetDirectoryBuffer"]
    
    subgraph "Metadata Construction"
        Buffer --> Tables["Metadata Table Streams"]
        Buffer --> Heaps["Blob, Guid, String Heaps"]
        Buffer --> MethodSerial["IMethodBodySerializer"]
    end
    
    MethodSerial --> CIL["CilMethodBodySerializer"]
    MethodSerial --> Native["NativeMethodBodySerializer"]
    
    Buffer --> PEImage["PEImage"]
    PEImage --> PEFile["PEFile / Disk"]
```

The build process uses a `DotNetDirectoryBuffer` to allocate metadata rows and assign new tokens via a `TokenMapping` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:19-21](). It supports advanced scenarios like strong-name signing [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:129-135]() and preserving original metadata stream order [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:139-143]().

For details, see [Building PE Files](#5.1).

Sources: [src/AsmResolver.DotNet/Builder/ManagedPEImageBuilder.cs:79-145](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.cs:141-161](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryFactory.cs:72-152]()

## Reference Importing

Reference importing enables creating references to members defined in external .NET modules. The `ReferenceImporter` ensures that when a member from Assembly A is used in Assembly B, all necessary `TypeReference`, `MemberReference`, and `AssemblyReference` rows are correctly created in Assembly B's metadata.

| Feature | Description |
|---------|-------------|
| **Type Import** | Converts `TypeDefinition` to `TypeReference` with appropriate `ResolutionScope` [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:45-78](). |
| **Member Import** | Imports methods and fields, ensuring their signatures and declaring types are also imported [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:114-161](). |
| **Reflection Support** | Allows importing types and members directly from .NET `System.Type` and `MemberInfo` objects. |

For details, see [Reference Importing](#5.3).

Sources: [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.TokenProvider.cs:14-132](), [src/AsmResolver.DotNet/Builder/DotNetDirectoryBuffer.CodedIndices.cs:38-57]()

## Member Cloning

Member cloning performs deep copies of metadata members (types, methods, fields) from one module to another. Unlike reference importing, which creates a link, cloning creates a new, independent definition.

```mermaid
classDiagram
    class MemberCloner {
        +Include(IMemberDefinition member)
        +Clone() MemberCloneResult
    }
    class MemberCloneContext {
        +ModuleDefinition TargetModule
        +CloneContextAwareReferenceImporter Importer
        +IDictionary ClonedMembers
    }
    class MemberCloneResult {
        +ClonedMembers
        +GetClonedMember(original)
    }

    MemberCloner ..> MemberCloneContext : creates
    MemberCloner ..> MemberCloneResult : produces
    MemberCloneContext --> "1" MemberCloneResult : populates
```

The `MemberCloner` uses a `CloneContextAwareReferenceImporter` to ensure that if two related members (e.g., a class and its method) are cloned together, the cloned method points to the cloned class rather than the original [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:9-15]().

For details, see [Member Cloning](#5.2).

Sources: [src/AsmResolver.DotNet/Cloning/MemberCloner.cs:16-121](), [test/AsmResolver.DotNet.Tests/Cloning/MetadataClonerTest.cs:45-58]()

## Signature Comparison and Resolution

AsmResolver provides tools to compare metadata signatures (e.g., checking if two `MethodSignature` objects are semantically equivalent) and to resolve references to their actual definitions.

- **SignatureComparer**: Checks for equality between types and signatures, accounting for generic parameters and module boundaries.
- **MetadataResolver**: Locates the `TypeDefinition` or `MethodDefinition` corresponding to a `TypeReference` or `MemberReference` by searching through assembly dependencies.

For details, see [Signature Comparison and Resolution](#5.4).

## CIL Method Bodies and Serialization

The `CilMethodBody` represents the executable code of a method. During the build process, the `CilMethodBodySerializer` converts these high-level instruction collections into raw bytes [src/AsmResolver.DotNet/Code/Cil/CilMethodBodySerializer.cs:94-111]().

- **MaxStack Calculation**: Can be automatically computed during build [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:120-125]().
- **Label Verification**: Ensures branch targets are valid [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:134-139]().
- **Stack Analysis**: Extensions like `GetStackPopCount` and `GetStackPushCount` help analyze stack behavior [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs:23-39]().

Sources: [src/AsmResolver.DotNet/Code/Cil/CilMethodBody.cs:30-105](), [src/AsmResolver.DotNet/Code/Cil/CilInstructionExtensions.cs:134-158]()

## Single-File Bundles

AsmResolver supports the .NET "Single-File" AppHost format. This allows reading and writing the bundle manifest that contains embedded assemblies and native libraries.

For details, see [Single-File Bundles](#5.5).

## Type Memory Layout

The library can compute the exact memory layout of .NET value types (structs), including field offsets and total size, mimicking the behavior of the CLR's `LayoutKind.Sequential` and `LayoutKind.Explicit`.

For details, see [Type Memory Layout](#5.6).

## PDB Symbol Support

AsmResolver includes support for reading both legacy Windows PDBs and modern Portable PDBs, allowing developers to map CIL instructions back to source code locations.

For details, see [PDB Symbol Support](#5.7).

---

