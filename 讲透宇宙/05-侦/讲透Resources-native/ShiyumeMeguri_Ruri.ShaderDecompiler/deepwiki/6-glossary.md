<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DecompileContract.cs](DecompileContract.cs)
- [Pipeline/Backend/EmissionPlan.cs](Pipeline/Backend/EmissionPlan.cs)
- [Pipeline/Native/NativeLibraryResolver.cs](Pipeline/Native/NativeLibraryResolver.cs)
- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Spirv/Decoration.cs](Spirv/Decoration.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page provides definitions for key terms and concepts used within the Ruri.ShaderDecompiler codebase. It aims to clarify the purpose, implementation, and relationships of various components, offering a technical reference for developers working with the decompiler.

## Core Shader Binary Formats

### SPIR-V
SPIR-V (Standard Portable Intermediate Representation - V) is a Khronos Group-defined intermediate language for parallel computation and graphics. It is a binary format that represents shaders in a hardware-agnostic way, allowing them to be compiled for various graphics APIs (Vulkan, OpenGL, OpenCL, etc.). In Ruri.ShaderDecompiler, SPIR-V serves as the primary intermediate representation for all shaders after the initial frontend conversion.
Sources: [DecompileContract.cs:24-25]()

### DXBC/DXIL
DXBC (DirectX Bytecode) and DXIL (DirectX Intermediate Language) are Microsoft's proprietary shader binary formats for DirectX.
*   **DXBC**: The legacy format used for shader models up to 5.x. [DecompileContract.cs:17-18]()
*   **DXIL**: A newer, LLVM-based intermediate representation used for DirectX 12 and later. It can exist as raw LLVM bitcode or within a container. [DecompileContract.cs:20-21]()

The decompiler handles both formats, converting them to SPIR-V using native tools like `dxil-spirv-c-shared.dll` [Native/NativeLibraryResolver.cs:7-9]().

### SMOL-V
SMOL-V is a compact, optimized binary format for SPIR-V, often used by Unity to reduce shader size. The Ruri.ShaderDecompiler includes functionality to decode SMOL-V back into standard SPIR-V for processing.
Sources: (Implicit from Unity integration context, not explicitly defined as a term in provided files, but mentioned in the TOC)

## Decompilation Pipeline Concepts

### DecompileStage
An enumeration representing the various stages of the decompilation pipeline. It tracks the progress of a decompile operation and is reported on failure to pinpoint where an issue occurred.
Examples include `FrontendConversion`, `ScalarLayoutNormalization`, `ConstantBufferStructuring`, `SymbolInjection`, and `SourceEmission`.
Sources: [DecompileContract.cs:31-57]()

### PipelineStage
An enumeration representing the type of shader stage (e.g., Vertex, Fragment, Compute, RayGeneration). This information is read from the module's entry point, rather than external tables, to ensure accuracy.
Sources: [DecompileContract.cs:113-131]()

### CpuAdmissionGate
(Not explicitly defined in provided files, but mentioned in TOC as part of batch decompilation and concurrency)
This likely refers to a mechanism for CPU-aware throttling during batch decompilation, managing the number of concurrent operations to prevent system overload.

## Backend Emission

### EmissionPlan
A class that encapsulates all the decisions and metadata required by the source backend (e.g., `spirv-cross`) to emit high-level source code from a SPIR-V module. It includes information that the SPIR-V module itself cannot carry, such as the target language (`EmitLanguage`), vertex attribute semantics, and details about flattened blocks.
Sources: [Pipeline/Backend/EmissionPlan.cs:39-50]()

### EmitLanguage
An enumeration within `EmissionPlan` that specifies the target source language for emission. Currently, this is either `Hlsl` or `Glsl`. GLSL is used for specific shader types (ray-tracing, mesh, buffer-device-address) that the backend might not fully support in HLSL.
Sources: [Pipeline/Backend/EmissionPlan.cs:8-12](), [Pipeline/Backend/EmissionPlan.cs:41]()

### FlattenedBlock
A record within `EmissionPlan` that describes a constant buffer (or similar block) whose members will be "flattened" by the backend. This means that instead of being accessed as `block.member`, they are accessed as `block_member`. The `AuthoredMembers` list specifies which members should have their original, authored names restored, while others will retain generated placeholder names.
Sources: [Pipeline/Backend/EmissionPlan.cs:29-36]()

### AuthoredMembers
A property within `FlattenedBlock` that is a list of `uint` IDs. These IDs correspond to the member indices whose names should be restored to their bare symbols in the emitted source code. Members not in this list will keep their generated `variable_member` names.
Sources: [Pipeline/Backend/EmissionPlan.cs:29]()

### VertexAttributeSemantic
A record within `EmissionPlan` that associates a SPIR-V `Location` with a D3D `Semantic` string for vertex inputs. This is crucial for correctly declaring vertex shader inputs in HLSL.
Sources: [Pipeline/Backend/EmissionPlan.cs:15]()

## SPIR-V Module Model & Analysis

### Decoration
A static class containing `const uint` fields that represent SPIR-V decoration IDs. Decorations are metadata attached to SPIR-V instructions or operands, providing additional information about their meaning or layout. Examples include `Block`, `BufferBlock`, `Location`, `Binding`, `DescriptorSet`, and `Offset`. These are distinct from opcodes and are used extensively for resource binding, block layout, and matrix packing.
Sources: [Spirv/Decoration.cs:11-41]()

### BufferBlock
A specific `Decoration` ID (`3`) used to mark a uniform block as a storage buffer (SSBO) in SPIR-V 1.0 modules. This is important because the dedicated `StorageBuffer` storage class was only introduced in SPIR-V 1.3. Without this decoration, older SSBOs would be incorrectly identified as uniform buffers.
Sources: [Spirv/Decoration.cs:20-25]()

### descriptor set/binding
These are SPIR-V decorations (`DescriptorSet` and `Binding`) that specify how resources are organized and bound in a shader.
*   **DescriptorSet**: A grouping of resources (e.g., textures, samplers, uniform buffers) that can be bound together. [Spirv/Decoration.cs:37]()
*   **Binding**: The specific index within a descriptor set where a resource is located. [Spirv/Decoration.cs:36]()

## Unity Integration

### keyword universe
In the context of Unity ShaderLab, the "keyword universe" refers to the set of all keywords declared for a shader pass using `#pragma multi_compile_local`. These keywords define the different permutations (variants) of a shader that the Unity compiler will generate. The `VariantChainWriter` is responsible for declaring these keywords.
Sources: [Unity/ShaderLab/VariantChainWriter.cs:4-5](), [Unity/ShaderLab/VariantChainWriter.cs:63-67]()

### stage guard
A preprocessor directive, typically `#ifdef SHADER_STAGE_*`, used in Unity ShaderLab to conditionally compile code based on the shader stage (e.g., vertex, fragment). This prevents collisions between declarations from different stages within a single ShaderLab source file.
Sources: [Unity/ShaderLab/VariantChainWriter.cs:13-16](), [Unity/ShaderLab/VariantChainWriter.cs:129-133]()

### catch-all branch
In Unity ShaderLab's variant chain, this refers to the final `#else` block in an `#if / #elif / #else` sequence. Every possible keyword permutation must resolve to a shader body; if a permutation falls through all specific `#if` and `#elif` conditions, it will execute the code in the `#else` block. This prevents "Did not find shader kernel 'main'" errors.
Sources: [Unity/ShaderLab/VariantChainWriter.cs:19-21]()

### SymbolStripped
(Not explicitly defined in provided files, but mentioned in TOC)
This likely refers to a state where a shader binary has had its original, human-readable symbols (like variable names, function names) removed, often for optimization or obfuscation. The decompiler's goal is to restore these symbols where possible.

### unstructured block
(Not explicitly defined in provided files, but mentioned in TOC)
This likely refers to a block of memory or data in a shader (e.g., a constant buffer) that lacks clear, named member definitions, appearing as a flat array of bytes or scalars. The decompiler's constant buffer structuring passes aim to rebuild these into typed structs with named members.

## Other Terms

### ShaderBinaryFormat
An enumeration that identifies the container format of a compiled shader binary, such as `Dxbc`, `Dxil`, or `SpirV`. `Unknown` allows for automatic detection based on magic bytes. This refers to the container, not necessarily the shader model.
Sources: [DecompileContract.cs:12-25]()

### NativeLibraryResolver
A utility class responsible for locating and loading native libraries (e.g., `dxil-spirv-c-shared.dll`) required by the decompiler. It probes various directories, including NuGet runtime folders and the assembly's own directory, to ensure the correct native binaries are found.
Sources: [Pipeline/Native/NativeLibraryResolver.cs:22-23]()

### DecompileOptions
A class that holds engine-agnostic settings for a decompilation operation. This includes the input `ShaderBinaryFormat`, optional `Symbols` for naming, `UnityMetadata` for Unity-specific context, the target `ShaderModel`, and an optional `SymbolEnricher` callback. It also allows specifying a `DebugDumpDirectory` for diagnostic output.
Sources: [DecompileContract.cs:60-103]()

### DecompileResult
A class that encapsulates the outcome of a decompilation, including whether it was `Success`, the `SourceCode`, `ErrorMessage` on failure, the `FailedStage`, and various intermediate SPIR-V snapshots for debugging.
Sources: [DecompileContract.cs:141-183]()

## Diagrams

### Diagram: Decompile Pipeline Stages and Data Flow
```mermaid
graph TD
    A[Shader Binary Input] --> B{Detect Format};
    B -- DXBC/DXIL --> C[FrontendConversion (dxil-spirv)];
    B -- SPIR-V --> D[SpirV Input];
    C --> E[SPIR-V Module];
    D --> E;
    E -- DecompileStage.FrontendConversion --> F[ScalarLayoutNormalization];
    F -- DecompileStage.ScalarLayoutNormalization --> G[InterstageSlotAssignment];
    G -- DecompileStage.InterstageSlotAssignment --> H[ConstantBufferStructuring];
    H -- DecompileStage.ConstantBufferStructuring --> I[SymbolEnrichment (Optional)];
    I --> J[SymbolInjection];
    J -- DecompileStage.SymbolInjection --> K[SourceEmission (spirv-cross)];
    K -- DecompileStage.SourceEmission --> L[High-Level Source Output];

    subgraph "DecompileResult Snapshots"
        E -- SpirvAfterFrontend --> M[SpirvAfterFrontend];
        H -- SpirvAfterStructuring --> N[SpirvAfterStructuring];
        J -- SpirvAfterSymbolInjection --> O[SpirvAfterSymbolInjection];
        K -- FinalSpirv --> P[FinalSpirv];
    end

    L --> Q[DecompileResult.SourceCode];
    Q --> R[ShaderLabWriter (Unity)];
    R --> S[ShaderLabDocument];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style S fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [DecompileContract.cs:31-57](), [DecompileContract.cs:159-170](), [Unity/ShaderLab/ShaderLabWriter.cs:11]()

### Diagram: EmissionPlan and its Components
```mermaid
classDiagram
    class "EmissionPlan" {
        +EmitLanguage Language
        +List~VertexAttributeSemantic~ VertexAttributes
        +List~FlattenedBlock~ FlattenedBlocks
        +EntryPointSelection EntryPoint
        +uint ShaderModel
    }

    class "EmitLanguage" {
        Hlsl
        Glsl
    }

    class "VertexAttributeSemantic" {
        +uint Location
        +string Semantic
    }

    class "FlattenedBlock" {
        +uint VariableId
        +uint StructTypeId
        +IReadOnlyList~uint~ AuthoredMembers
    }

    "EmissionPlan" *-- "EmitLanguage" : "has"
    "EmissionPlan" *-- "VertexAttributeSemantic" : "contains"
    "EmissionPlan" *-- "FlattenedBlock" : "contains"
```
Sources: [Pipeline/Backend/EmissionPlan.cs:8-12](), [Pipeline/Backend/EmissionPlan.cs:15](), [Pipeline/Backend/EmissionPlan.cs:29-36](), [Pipeline/Backend/EmissionPlan.cs:39-50]()

### Diagram: Unity ShaderLab Variant Chain Writing
```mermaid
graph TD
    A[UnityShaderMetadata] --> B[ShaderLabWriter.WriteSplit];
    B --> C[IndentedWriter];
    C --> D[WriteProperties];
    C --> E[WriteSubShader];
    E --> F[WritePass];
    F --> G[VariantChainWriter.WriteProgram];

    subgraph "VariantChainWriter.WriteProgram"
        G --> H[HLSLPROGRAM block];
        H --> I[#pragma target 5.0];
        H --> J[#pragma use_dxc];
        H --> K[#include "HLSLSupport.cginc"];
        H --> L[Stage Pragmas (e.g., #pragma vertex main)];
        H --> M[EffectiveKeywordNames];
        M --> N[#pragma multi_compile_local _ KEYWORD];
        N --> O[WriteStage (per stage)];
    end

    subgraph "VariantChainWriter.WriteStage"
        O --> P[#ifdef SHADER_STAGE_* (stage guard)];
        P --> Q[Group SubPrograms by KeywordIndices];
        Q -- Single Group --> R[WriteVariantHeader];
        Q -- Single Group --> S[WriteBody (inline)];
        Q -- Multiple Groups --> T[#if KEYWORD_CONDITION];
        T --> U[WriteVariantHeader];
        T --> V[WriteBody (split or inline)];
        V --> W[#elif KEYWORD_CONDITION];
        W --> X[WriteVariantHeader];
        X --> Y[WriteBody (split or inline)];
        Y --> Z[#else (catch-all branch)];
        Z --> AA[WriteVariantHeader];
        AA --> BB[WriteBody (split or inline)];
        BB --> CC[#endif];
        CC --> DD[ENDHLSL];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style DD fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [Unity/ShaderLab/ShaderLabWriter.cs:22-46](), [Unity/ShaderLab/VariantChainWriter.cs:23-77](), [Unity/ShaderLab/VariantChainWriter.cs:107-158]()