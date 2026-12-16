<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 4 LibCpp2IL · fetched 2026-11-16 -->

# LibCpp2IL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCpp2IL/ClassReadingBinaryReader.cs](LibCpp2IL/ClassReadingBinaryReader.cs)
- [LibCpp2IL/Elf/ElfFile.cs](LibCpp2IL/Elf/ElfFile.cs)
- [LibCpp2IL/Il2CppBinary.cs](LibCpp2IL/Il2CppBinary.cs)
- [LibCpp2IL/LibCpp2IlUtils.cs](LibCpp2IL/LibCpp2IlUtils.cs)
- [LibCpp2IL/Metadata/Il2CppMetadata.cs](LibCpp2IL/Metadata/Il2CppMetadata.cs)
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs](LibCpp2IL/Metadata/Il2CppMethodDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs](LibCpp2IL/Metadata/Il2CppTypeDefinition.cs)
- [LibCpp2IL/NintendoSwitch/NsoFile.cs](LibCpp2IL/NintendoSwitch/NsoFile.cs)
- [LibCpp2IL/PE/PE.cs](LibCpp2IL/PE/PE.cs)
- [LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs](LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs)

</details>



LibCpp2IL is the core parsing library in the Cpp2IL project responsible for loading, analyzing, and extracting data from IL2CPP-compiled binaries and their associated metadata (`global-metadata.dat`). It provides a platform-agnostic interface for examining IL2CPP binaries across various formats while managing version-specific differences in the IL2CPP format (v23 through v108+).

For details on the metadata structures, see [Metadata System](#4.1). For details on specific file formats, see [Binary Parsers](#4.2).

## Library Architecture

The following diagram illustrates the relationship between the base reading classes, the format-specific binary parsers, and the metadata management system.

**LibCpp2IL Core Class Hierarchy**
```mermaid
classDiagram
    direction TB
    class ClassReadingBinaryReader {
        <<abstract>>
        +bool is32Bit
        +ulong PointerSize
        +ReadPrimitive(Type type)
        +ReadUnityCompressedUIntAtRawAddr()
    }
    class Il2CppBinary {
        <<abstract>>
        +InstructionSetId InstructionSetId
        +Init(LibCpp2IlContext context)
        +MapVirtualAddressToRaw(ulong uiAddr)
        +GetMethodPointer(int methodIndex, ...)
    }
    class Il2CppMetadata {
        +Il2CppTypeDefinition[] typeDefs
        +Il2CppMethodDefinition[] methodDefs
        +ReadFrom(byte[] bytes, UnityVersion unityVersion)$
        +GetStringFromIndex(int index)
    }
    class LibCpp2IlContext {
        +Il2CppBinary Binary
        +Il2CppMetadata Metadata
        +Initialize()
    }

    ClassReadingBinaryReader <|-- Il2CppBinary
    ClassReadingBinaryReader <|-- Il2CppMetadata
    Il2CppBinary <|-- PE
    Il2CppBinary <|-- ElfFile
    Il2CppBinary <|-- NsoFile
    
    LibCpp2IlContext o-- Il2CppBinary : manages
    LibCpp2IlContext o-- Il2CppMetadata : manages
    Il2CppBinary ..> Il2CppMetadata : references during Init
```
Sources: [LibCpp2IL/ClassReadingBinaryReader.cs:11-35](), [LibCpp2IL/Il2CppBinary.cs:13-73](), [LibCpp2IL/Metadata/Il2CppMetadata.cs:15-76](), [LibCpp2IL/PE/PE.cs:10-12](), [LibCpp2IL/Elf/ElfFile.cs:12-13](), [LibCpp2IL/NintendoSwitch/NsoFile.cs:11-12]().

## Core Components

### Binary Registration Structs
The library initializes by locating the `Il2CppCodeRegistration` and `Il2CppMetadataRegistration` structures within the binary. These structures act as the entry point for linking metadata definitions to actual executable code.

- **Initialization**: The `Init` method in `Il2CppBinary` triggers the search for these structs and populates internal caches like `_genericInsts` and `_methodPointers`. [LibCpp2IL/Il2CppBinary.cs:78-120]()
- **Fallback**: If standard search heuristics fail, the `OnRegistrationStructLocationFailure` event allows plugins to provide the addresses. [LibCpp2IL/Il2CppBinary.cs:108-113]()

Sources: [LibCpp2IL/Il2CppBinary.cs:15-120]().

### ClassReadingBinaryReader
This is the base class for all IL2CPP-related readers. It extends `EndianAwareBinaryReader` to provide support for:
- **Architecture Awareness**: Handles 32-bit vs 64-bit pointer sizes via `is32Bit` and `PointerSize`. [LibCpp2IL/ClassReadingBinaryReader.cs:20-23]()
- **Unity Compression**: Implements `ReadUnityCompressedUIntAtRawAddr` for reading variable-length integers used in metadata blobs and `ReadUnityCompressedIntAtRawAddr` for signed variants. [LibCpp2IL/ClassReadingBinaryReader.cs:80-157]()
- **Versioned Reading**: Supports reading objects that inherit from `ReadableClass`, allowing fields to be conditionally read based on the `MetadataVersion` using the `VersionAttribute`. [LibCpp2IL/ClassReadingBinaryReader.cs:164-181]()

Sources: [LibCpp2IL/ClassReadingBinaryReader.cs:11-200]().

## Data Representation

LibCpp2IL represents IL2CPP structures using classes that mirror the underlying C++ structs but add high-level properties for navigation.

| Class | Purpose | Key Property |
| :--- | :--- | :--- |
| `Il2CppTypeDefinition` | Represents a managed class/struct definition in metadata. | `Namespace`, `VTable`, `IsValueType` |
| `Il2CppMethodDefinition` | Represents a managed method definition. | `MethodPointer`, `Parameters`, `ReturnType` |
| `Il2CppParameterDefinition` | Represents a method parameter in metadata. | `typeIndex`, `nameIndex` |
| `Il2CppFieldDefinition` | Represents a class field in metadata. | `typeIndex`, `nameIndex` |

**Metadata to Binary Mapping**
```mermaid
graph LR
    subgraph "Metadata Space (global-metadata.dat)"
        MD["Il2CppMethodDefinition"]
        TD["Il2CppTypeDefinition"]
        MD_IDX["MethodIndex (Global)"]
    end

    subgraph "Code Entity Space (Binary)"
        MP["Method Implementation (Code Address)"]
        CGM["Il2CppCodeGenModule"]
        CR["Il2CppCodeRegistration"]
    end

    MD -- "MethodPointer (getter)" --> MP
    MD -- "token" --> CGM
    MD_IDX -- "Lookup in CodeGenModule" --> MP
    CR -- "genericMethodPointers" --> MP
    TD -- "CodeGenModule (getter)" --> CGM
```
Sources: [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:47-74](), [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:136-150](), [LibCpp2IL/Il2CppBinary.cs:130-140]().

## Version Compatibility

The library handles significant format shifts across Unity versions:
- **v24.2**: Introduced `Il2CppCodeGenModule`, moving method pointers from a single global array to per-assembly arrays. [LibCpp2IL/Metadata/Il2CppMetadata.cs:125]()
- **v27**: Removed `metadataUsageLists` and moved them to the binary. [LibCpp2IL/Metadata/Il2CppMetadata.cs:35-58]()
- **v29**: Overhauled custom attributes, moving from `Il2CppCustomAttributeTypeRange` to `Il2CppCustomAttributeDataRange`. [LibCpp2IL/Metadata/Il2CppMetadata.cs:33-51]()
- **v31**: Added `returnParameterToken` to the `Il2CppMethodDefinition` structure. [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:14]()
- **v108+**: Introduced variable-width indexing (`Il2CppVariableWidthIndex<T>`) and moved `methodSpecs` and `genericMethodTables` into the metadata file. [LibCpp2IL/Metadata/Il2CppMetadata.cs:40-55]()

Sources: [LibCpp2IL/Metadata/Il2CppMetadata.cs:15-154](), [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:9-28]().

## Reflection Helpers

The `LibCpp2ILUtils` class provides static methods to convert raw metadata indices and structures into human-readable or reflection-ready data.

- **Type Naming**: `GetTypeName` resolves `Il2CppType` or `Il2CppTypeDefinition` into strings, including generic parameters and namespace handling. [LibCpp2IL/LibCpp2ILUtils.cs:55-172]()
- **Default Values**: `GetDefaultValue` parses the raw data blob associated with fields or parameters to return actual objects (strings, primitives, etc.). [LibCpp2IL/LibCpp2ILUtils.cs:159-204]()

Sources: [LibCpp2IL/LibCpp2ILUtils.cs:12-204]().

---

