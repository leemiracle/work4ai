<!-- source: DeepWiki mcp.deepwiki.com · repo SamboyCoding/Cpp2IL · page 10 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cpp2IL.Core.Tests/PrimitiveTests.cs](Cpp2IL.Core.Tests/PrimitiveTests.cs)
- [Cpp2IL.Core/Analysis/LocalVariables.cs](Cpp2IL.Core/Analysis/LocalVariables.cs)
- [Cpp2IL.Core/Cpp2IlApi.cs](Cpp2IL.Core/Cpp2IlApi.cs)
- [Cpp2IL.Core/Cpp2IlRuntimeArgs.cs](Cpp2IL.Core/Cpp2IlRuntimeArgs.cs)
- [Cpp2IL.Core/Extensions/MiscExtensions.cs](Cpp2IL.Core/Extensions/MiscExtensions.cs)
- [Cpp2IL.Core/ISIL/Instruction.cs](Cpp2IL.Core/ISIL/Instruction.cs)
- [Cpp2IL.Core/IlGenerator.cs](Cpp2IL.Core/IlGenerator.cs)
- [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs](Cpp2IL.Core/InstructionSets/X86InstructionSet.cs)
- [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs](Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs)
- [Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs](Cpp2IL.Core/Model/Contexts/HasCustomAttributes.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs)
- [Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs](Cpp2IL.Core/Utils/AsmResolver/AsmResolverUtils.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToFieldDescriptor.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToMethodDescriptor.cs)
- [Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs](Cpp2IL.Core/Utils/AsmResolver/ContextToTypeSignature.cs)
- [Cpp2IL.Core/Utils/MiscUtils.cs](Cpp2IL.Core/Utils/MiscUtils.cs)
- [Cpp2IL/CommandLineArgs.cs](Cpp2IL/CommandLineArgs.cs)
- [Cpp2IL/Program.cs](Cpp2IL/Program.cs)
- [LibCpp2IL/BinarySearcher.cs](LibCpp2IL/BinarySearcher.cs)
- [LibCpp2IL/BinaryStructures/Il2CppMetadataRegistration.cs](LibCpp2IL/BinaryStructures/Il2CppMetadataRegistration.cs)
- [LibCpp2IL/BinaryStructures/Il2CppTypeEnum.cs](LibCpp2IL/BinaryStructures/Il2CppTypeEnum.cs)
- [LibCpp2IL/ClassReadingBinaryReader.cs](LibCpp2IL/ClassReadingBinaryReader.cs)
- [LibCpp2IL/Cpp2IlMethodRef.cs](LibCpp2IL/Cpp2IlMethodRef.cs)
- [LibCpp2IL/Elf/ElfFile.cs](LibCpp2IL/Elf/ElfFile.cs)
- [LibCpp2IL/Il2CppBinary.cs](LibCpp2IL/Il2CppBinary.cs)
- [LibCpp2IL/LibCpp2IlMain.cs](LibCpp2IL/LibCpp2IlMain.cs)
- [LibCpp2IL/LibCpp2IlUtils.cs](LibCpp2IL/LibCpp2IlUtils.cs)
- [LibCpp2IL/Metadata/Il2CppMetadata.cs](LibCpp2IL/Metadata/Il2CppMetadata.cs)
- [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs](LibCpp2IL/Metadata/Il2CppMethodDefinition.cs)
- [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs](LibCpp2IL/Metadata/Il2CppTypeDefinition.cs)
- [LibCpp2IL/MetadataUsage.cs](LibCpp2IL/MetadataUsage.cs)
- [LibCpp2IL/MetadataUsageType.cs](LibCpp2IL/MetadataUsageType.cs)
- [LibCpp2IL/NintendoSwitch/NsoFile.cs](LibCpp2IL/NintendoSwitch/NsoFile.cs)
- [LibCpp2IL/PE/PE.cs](LibCpp2IL/PE/PE.cs)
- [LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs](LibCpp2IL/Reflection/Il2CppParameterReflectionData.cs)
- [LibCpp2IL/Reflection/LibCpp2IlReflectionCache.cs](LibCpp2IL/Reflection/LibCpp2IlReflectionCache.cs)
- [LibCpp2IL/Wasm/WasmFile.cs](LibCpp2IL/Wasm/WasmFile.cs)
- [LibCpp2IL/Wasm/WasmMemoryBlock.cs](LibCpp2IL/Wasm/WasmMemoryBlock.cs)
- [README.md](README.md)
- [StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/ByRefTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericInstanceTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/GenericParameterTypeInfoProviderWrapper.cs)
- [StableNameDotNet/Providers/IFieldInfoProvider.cs](StableNameDotNet/Providers/IFieldInfoProvider.cs)
- [StableNameDotNet/Providers/ITypeInfoProvider.cs](StableNameDotNet/Providers/ITypeInfoProvider.cs)
- [StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs](StableNameDotNet/Providers/PointerTypeInfoProviderWrapper.cs)
- [StableNameDotNet/StableNameGenerator.cs](StableNameDotNet/StableNameGenerator.cs)
- [StableNameDotNet/UniqueIdentifierGenerator.cs](StableNameDotNet/UniqueIdentifierGenerator.cs)

</details>



This glossary defines technical terms, jargon, and abbreviations specific to the Cpp2IL codebase. It serves as a reference for onboarding engineers to understand the mapping between IL2CPP concepts and the internal Cpp2IL implementation.

## Core Concepts & Analysis Contexts

The analysis context system is the primary abstraction layer used to represent the structure of an IL2CPP application.

### Analysis Context Hierarchy
The codebase uses a hierarchical context system to wrap raw metadata and provide a unified API for analysis.

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **ApplicationAnalysisContext** | The root context representing the entire loaded game. It holds references to the binary, metadata, and all assemblies. | [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-24]() |
| **AssemblyAnalysisContext** | Represents a single managed assembly (DLL) within the application. | [Cpp2IL.Core/Model/Contexts/AssemblyAnalysisContext.cs:17-18]() |
| **TypeAnalysisContext** | Represents a class, struct, enum, or interface. It tracks methods, fields, and nested types. | [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:13-14]() |
| **MethodAnalysisContext** | Represents a function body and its metadata. This is where disassembly and ISIL conversion occur. | [LibCpp2IL/Metadata/Il2CppMethodDefinition.cs:11-12]() |
| **SystemTypesContext** | A specialized context containing references to commonly-used System types (e.g., `System.Void`, `System.String`). | [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:56-58]() |

**Sources:** [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-63](), [LibCpp2IL/Metadata/Il2CppTypeDefinition.cs:13-14]()

### ISIL (Instruction-Set Independent Language)
An intermediate representation (IR) used to abstract away architecture-specific machine code (x86, ARM, WASM) into a common format for analysis.

*   **OpCode**: The mnemonic representing the operation (e.g., `Move`, `Add`, `Call`). [Cpp2IL.Core/ISIL/Instruction.cs:14-25]()
*   **Instruction**: The core object representing a single ISIL operation, containing an index, opcode, and operands. [Cpp2IL.Core/ISIL/Instruction.cs:10-12]()
*   **ControlFlowGraph**: A graph structure built from ISIL instructions, composed of `Block` entities to facilitate intelligent analysis and IL generation. [Cpp2IL.Core/IlGenerator.cs:133-148]()

**Sources:** [Cpp2IL.Core/ISIL/Instruction.cs:10-57](), [Cpp2IL.Core/IlGenerator.cs:133-150]()

## IL2CPP Specific Terms

### CodeRegistration & MetadataRegistration
These are the two primary structures IL2CPP uses to initialize its runtime.
*   **Il2CppCodeRegistration**: Contains pointers to method bodies, generic method pointers, and custom attribute generators (pre-v27). [LibCpp2IL/Il2CppBinary.cs:30-34]()
*   **Il2CppMetadataRegistration**: Contains pointers to type definitions, field offsets, and generic instances. [LibCpp2IL/Il2CppBinary.cs:29-44]()

### Binary Searcher
A utility used to locate the `CodeRegistration` and `MetadataRegistration` structures within a binary when symbols are stripped. It uses heuristics like searching for the `mscorlib.dll` string or known method counts.

**Sources:** [LibCpp2IL/BinarySearcher.cs:89-111](), [LibCpp2IL/BinarySearcher.cs:114-138]()

### RGCTX (Runtime Generic Context)
Data structures used by IL2CPP to handle generic types and methods at runtime. These were moved from metadata to the binary in v24.2.

**Sources:** [LibCpp2IL/Metadata/Il2CppMetadata.cs:37-46](), [LibCpp2IL/Il2CppBinary.cs:45-46]()

## Code Entity Mapping

The following diagrams bridge the gap between high-level reverse engineering concepts and the specific classes implemented in the Cpp2IL and LibCpp2IL projects.

### Data Flow: From Binary to Managed Contexts
Title: Binary and Metadata Loading Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Game Binary (PE/ELF/Wasm)"]
        B["global-metadata.dat"]
        C["Managed Assemblies"]
    end

    subgraph "Code Entity Space"
        direction LR
        Binary["Il2CppBinary"]
        Metadata["Il2CppMetadata"]
        AppContext["ApplicationAnalysisContext"]
        AsmCtx["AssemblyAnalysisContext"]
        
        Binary -->|Parsed by| BinaryParser["PE/ElfFile/WasmFile"]
        Metadata -->|Parsed by| MetadataParser["Il2CppMetadata.ReadFrom"]
        
        BinaryParser -->|Initializes| Binary
        MetadataParser -->|Initializes| Metadata
        
        Binary --- AppContext
        Metadata --- AppContext
        
        AppContext -->|Iterates| AsmCtx
    end

    A --- Binary
    B --- Metadata
    C --- AsmCtx
```
**Sources:** [LibCpp2IL/Il2CppBinary.cs:13-15](), [LibCpp2IL/Metadata/Il2CppMetadata.cs:95-108](), [Cpp2IL.Core/Model/Contexts/ApplicationAnalysisContext.cs:23-34]()

### Analysis & Output Pipeline
Title: Instruction Translation and Output Generation
```mermaid
graph TD
    subgraph "Code Entity Space"
        MAC["MethodAnalysisContext"]
        ISet["Cpp2IlInstructionSet"]
        ISIL["Instruction"]
        ILGen["IlGenerator"]
        
        MAC -->|Uses| ISet
        ISet -->|Translates to| ISIL
        ISIL -->|Input for| ILGen
        ILGen -->|Produces| CIL["CilMethodBody"]
        
        ISet -->|Impl| X86Set["X86InstructionSet"]
        ILGen -->|Calls| AsmRes["AsmResolverAssemblyPopulator"]
    end

    subgraph "Functional Roles"
        R1["Machine Code Disassembly"]
        R2["Generic IR Analysis"]
        R3["CIL Reconstruction"]
    end

    ISet --- R1
    ISIL --- R2
    ILGen --- R3
```
**Sources:** [Cpp2IL.Core/InstructionSets/X86InstructionSet.cs:54-73](), [Cpp2IL.Core/IlGenerator.cs:61-68](), [Cpp2IL.Core/Utils/AsmResolver/AsmResolverAssemblyPopulator.cs:14-21]()

## Technical Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **RVA** | Relative Virtual Address | Address of code/data relative to the base of the binary. [LibCpp2IL/Il2CppBinary.cs:73-74]() |
| **VA** | Virtual Address | The absolute address in memory. [LibCpp2IL/BinarySearcher.cs:78-82]() |
| **ISIL** | Instruction-Set Independent Language | Cpp2IL's internal IR for cross-architecture analysis. [Cpp2IL.Core/ISIL/Instruction.cs:10-12]() |
| **CA** | Custom Attribute | Metadata attributes applied to types/members. [LibCpp2IL/Metadata/Il2CppMetadata.cs:33-34]() |
| **Dummy DLL** | Managed Assembly Stubs | DLLs containing metadata but no real IL code (often `throw null`). [README.md:8-12]() |
| **VWI** | Variable Width Index | Metadata indices that change size (8, 16, or 32-bit) depending on the total count of that element type (v108+ / v24.2+). [LibCpp2IL/Metadata/Il2CppMetadata.cs:85-93]() |

**Sources:** [LibCpp2IL/Il2CppBinary.cs:73-74](), [LibCpp2IL/Metadata/Il2CppMetadata.cs:85-93](), [LibCpp2IL/BinarySearcher.cs:78-82]()