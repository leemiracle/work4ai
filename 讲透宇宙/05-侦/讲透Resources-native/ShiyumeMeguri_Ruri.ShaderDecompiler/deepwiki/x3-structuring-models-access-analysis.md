<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · extra page Structuring Models & Access Analysis · fetched 2026-11-16 -->

# Structuring Models & Access Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)
- [Spirv/Analysis/ModuleShape.cs](Spirv/Analysis/ModuleShape.cs)

</details>



This page details the components involved in analyzing and restructuring constant buffers within SPIR-V modules. The primary goal is to transform flat, untyped constant buffer layouts into structured, typed representations that are more amenable to decompilation into high-level shading languages like HLSL or GLSL. This process involves identifying memory access patterns, inferring data types, and rebuilding the SPIR-V module to reflect these inferred structures.

## Overview of Constant Buffer Structuring

The `ConstantBufferStructurer` [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:18-18]() orchestrates a series of stages to achieve this restructuring. It is invoked during the `DecompileStage.ConstantBufferStructuring` [Pipeline/DecompilePipeline.cs:66-67]() of the `DecompilePipeline` [Pipeline/DecompilePipeline.cs:29-29](). The core idea is to analyze how shader instructions access memory within constant buffers and use this information to reconstruct the original C-like struct definitions.

The process can be broadly summarized as:
1.  **Access Analysis**: Identifying all memory accesses to constant buffers.
2.  **Layout Inference**: Determining the size, offset, and type of each member within the constant buffer.
3.  **Model Building**: Creating a structured representation of the constant buffer.
4.  **SPIR-V Rewrite**: Modifying the SPIR-V module to use the new structured types.

## Key Components

### `AccessModel`

The `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]() is a central data structure that captures all identified memory accesses within a SPIR-V module relevant to constant buffer structuring. It's built by the `AccessModelBuilder` [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-14]() which performs a single pass over the SPIR-V instructions.

The `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]() stores:
*   `Accesses`: A list of `Access` [Spirv/ConstantBuffers/AccessModel.cs:12-12]() objects, each representing a memory access. An `Access` [Spirv/ConstantBuffers/AccessModel.cs:12-12]() includes the `OpAccessChain` [Spirv/ConstantBuffers/AccessModel.cs:14-14]() instruction, the `ResultId` [Spirv/ConstantBuffers/AccessModel.cs:15-15]() of the access chain, the `BaseId` [Spirv/ConstantBuffers/AccessModel.cs:16-16]() (the variable being accessed), and a list of `Indices` [Spirv/ConstantBuffers/AccessModel.cs:17-17]() (the components of the access chain).
*   `Reads`: A list of `ComponentReadProbe` [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]() objects, which are used to determine the type of data being read from a specific memory location.
*   `Writes`: Similar to `Reads`, but for write operations.
*   `ModuleShape`: A snapshot of the module's structural information, such as pointer types, struct members, and constant values [Spirv/ConstantBuffers/AccessModel.cs:20-20](). This is built by `ModuleShape.Build` [Spirv/Analysis/ModuleShape.cs:37-37]().

The `AccessModelBuilder` [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-14]() iterates through the SPIR-V instructions, identifying `OpAccessChain` [Spirv/ConstantBuffers/AccessModelBuilder.cs:30-30](), `OpLoad` [Spirv/ConstantBuffers/AccessModelBuilder.cs:36-36](), and `OpStore` [Spirv/ConstantBuffers/AccessModelBuilder.cs:42-42]() instructions to populate the `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]().

```mermaid
graph TD
    A[SpirvModule] --> B{AccessModelBuilder.Build};
    B --> C[AccessModel];
    C --> D[Accesses: List<Access>];
    C --> E[Reads: List<ComponentReadProbe>];
    C --> F[Writes: List<ComponentReadProbe>];
    C --> G[ModuleShape];

    subgraph "Access"
        D1[OpAccessChain]
        D2[ResultId]
        D3[BaseId]
        D4[Indices]
    end

    subgraph "ModuleShape"
        G1[SetBindingById]
        G2[PointerTypes]
        G3[VariablePointerTypes]
        G4[StructMembers]
        G5[VectorShapes]
        G6[ArrayTypes]
        G7[Constants]
        G8[ArrayStrides]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: AccessModel Construction**
Sources:
* [Spirv/ConstantBuffers/AccessModel.cs:10-20]()
* [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-45]()
* [Spirv/Analysis/ModuleShape.cs:10-34]()
* [Spirv/Analysis/ModuleShape.cs:37-37]()

### `BlockLayoutBuilder` and `BlockLayoutModel`

The `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() is responsible for inferring the structure of constant buffers based on the `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10](). It produces a `BlockLayoutModel` [Spirv/ConstantBuffers/BlockLayoutModel.cs:10-10](), which represents the proposed new layout for each constant buffer.

A `BlockLayoutModel` [Spirv/ConstantBuffers/BlockLayoutModel.cs:10-10]() contains:
*   `BlockLayouts`: A dictionary mapping the `ResultId` [Spirv/ConstantBuffers/BlockLayoutModel.cs:12-12]() of a constant buffer variable to its `BlockLayout` [Spirv/ConstantBuffers/BlockLayout.cs:10-10]().
*   `ModuleShape`: The same `ModuleShape` [Spirv/ConstantBuffers/BlockLayoutModel.cs:13-13]() used by the `AccessModel` [Spirv/ConstantBuffers/AccessModel.cs:10-10]().

Each `BlockLayout` [Spirv/ConstantBuffers/BlockLayout.cs:10-10]() describes a single constant buffer and includes:
*   `VariableId`: The SPIR-V `ResultId` [Spirv/ConstantBuffers/BlockLayout.cs:12-12]() of the constant buffer variable.
*   `Members`: A list of `MemberLayout` [Spirv/ConstantBuffers/MemberLayout.cs:10-10]() objects, representing the inferred members of the struct.
*   `Size`: The total size of the block in bytes [Spirv/ConstantBuffers/BlockLayout.cs:14-14]().

The `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() uses `FlatAccessChainParser` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]() and `SlotExpressionDecomposer` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]() to analyze access chains and determine member offsets and sizes.

Sources:
* [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/BlockLayoutModel.cs:10-13]()
* [Spirv/ConstantBuffers/BlockLayout.cs:10-14]()

### `FlatAccessChainParser`

The `FlatAccessChainParser` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]() is a utility class that takes an `OpAccessChain` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:12-12]() instruction and determines the byte offset and size of the accessed memory location within a flat buffer. It does this by traversing the indices of the access chain and consulting the `ModuleShape` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:14-14]() for type information (e.g., struct member offsets, array strides).

Key function: `Parse` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:16-16]() which returns a `FlatAccess` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:12-12]() object containing the `BaseId` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:13-13](), `Offset` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:14-14](), and `Size` [Spirv/ConstantBuffers/FlatAccessChainParser.cs:15-15]() of the access.

Sources:
* [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-15]()
* [Spirv/ConstantBuffers/FlatAccessChainParser.cs:16-16]()

### `SlotExpressionDecomposer`

The `SlotExpressionDecomposer` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]() is used to break down complex access chain indices into their constituent parts. For example, an index like `(x + y) * 4` would be decomposed to identify `x`, `y`, and the constant `4`. This is crucial for understanding dynamic indexing into arrays within constant buffers. It works by recursively analyzing `OpCompositeExtract` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:30-30](), `OpVectorShuffle` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:33-33](), `OpAccessChain` [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:36-36](), and other arithmetic operations.

Sources:
* [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]()
* [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:30-36]()

### `ComponentReadProbe`

A `ComponentReadProbe` [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]() represents a read operation from a specific memory location within a constant buffer. It stores the `ResultId` [Spirv/ConstantBuffers/ComponentReadProbe.cs:12-12]() of the `OpLoad` [Spirv/ConstantBuffers/ComponentReadProbe.cs:12-12]() instruction, the `PointerId` [Spirv/ConstantBuffers/ComponentReadProbe.cs:13-13]() of the memory location, and the `ComponentType` [Spirv/ConstantBuffers/ComponentReadProbe.cs:14-14]() (e.g., `float`, `int`, `uint`) of the data being read.

The `ComponentReadProbe` [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]() is used by the `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() to infer the data type of constant buffer members. By examining all reads from a particular offset, the builder can determine the most appropriate type (e.g., if both `float` and `vec4` reads occur, it might infer `vec4`).

Sources:
* [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-14]()

### `PlanModel`

The `PlanModel` [Spirv/ConstantBuffers/PlanModel.cs:10-10]() is the output of the constant buffer structuring process. It encapsulates all the information needed to rewrite the SPIR-V module.

It contains:
*   `BlockLayouts`: The `BlockLayoutModel` [Spirv/ConstantBuffers/PlanModel.cs:12-12]() describing the new constant buffer structures.
*   `NewTypes`: A list of `SpirvInstruction` [Spirv/ConstantBuffers/PlanModel.cs:13-13]() objects representing the newly created `OpTypeStruct` [Spirv/ConstantBuffers/PlanModel.cs:13-13]() and related type definitions.
*   `NewVariables`: A list of `SpirvInstruction` [Spirv/ConstantBuffers/PlanModel.cs:14-14]() objects for the new `OpVariable` [Spirv/ConstantBuffers/PlanModel.cs:14-14]() instructions that will replace the old flat buffer variables.
*   `Rewrites`: A list of `Rewrite` [Spirv/ConstantBuffers/PlanModel.cs:15-15]() objects, each detailing how an `OpAccessChain` [Spirv/ConstantBuffers/PlanModel.cs:15-15]() instruction should be modified to access the new structured types.

The `PlanModel` [Spirv/ConstantBuffers/PlanModel.cs:10-10]() is generated by the `PlanBuilder` [Spirv/ConstantBuffers/PlanBuilder.cs:10-10]() stage and is then used by the `ModuleRewriter` [Spirv/ConstantBuffers/ModuleRewriter.cs:10-10]() to apply the changes to the SPIR-V module.

Sources:
* [Spirv/ConstantBuffers/PlanModel.cs:10-15]()
* [Spirv/ConstantBuffers/PlanBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/ModuleRewriter.cs:10-10]()

### `StructuringContext`

The `StructuringContext` [Spirv/ConstantBuffers/StructuringContext.cs:10-10]() is a container for all the intermediate data and state required during the constant buffer structuring process. It's passed between the various structuring stages.

It holds:
*   `Module`: The `SpirvModule` [Spirv/ConstantBuffers/StructuringContext.cs:12-12]() being processed.
*   `Symbols`: The `SerializedProgramData` [Spirv/ConstantBuffers/StructuringContext.cs:13-13]() containing external symbol information.
*   `AccessModel`: The `AccessModel` [Spirv/ConstantBuffers/StructuringContext.cs:14-14]() built from the module.
*   `BlockLayoutModel`: The `BlockLayoutModel` [Spirv/ConstantBuffers/StructuringContext.cs:15-15]() representing the inferred layouts.
*   `PlanModel`: The `PlanModel` [Spirv/ConstantBuffers/StructuringContext.cs:16-16]() detailing the rewrite operations.
*   `NextId`: The next available SPIR-V `ResultId` [Spirv/ConstantBuffers/StructuringContext.cs:17-17]() for new instructions.
*   `Log`: A `StructuringLog` [Spirv/ConstantBuffers/StructuringContext.cs:18-18]() to record the actions taken during structuring.

The `StructuringContext` [Spirv/ConstantBuffers/StructuringContext.cs:10-10]() ensures that all stages operate on a consistent view of the module and its derived data.

Sources:
* [Spirv/ConstantBuffers/StructuringContext.cs:10-18]()

## Data Flow and Relationships

The constant buffer structuring process is a multi-stage pipeline, where each component builds upon the output of the previous one.

```mermaid
graph TD
    A[SpirvModule] --> B{AccessModelBuilder.Build};
    B --> C[AccessModel];
    C --> D{BlockLayoutBuilder.Build};
    D --> E[BlockLayoutModel];
    E --> F{PlanBuilder.Build};
    F --> G[PlanModel];
    G --> H{ModuleRewriter.Rewrite};
    H --> I[Rewritten SpirvModule];

    subgraph "AccessModel Construction"
        B -- uses --> J[ModuleShape.Build];
        C -- contains --> J;
    end

    subgraph "BlockLayout Inference"
        D -- uses --> K[FlatAccessChainParser];
        D -- uses --> L[SlotExpressionDecomposer];
        D -- uses --> M[ComponentReadProbe];
        E -- contains --> J;
    end

    subgraph "StructuringContext"
        SC[StructuringContext]
        SC -- holds --> A;
        SC -- holds --> C;
        SC -- holds --> E;
        SC -- holds --> G;
        SC -- holds --> N[SerializedProgramData];
        SC -- holds --> O[NextId];
        SC -- holds --> P[StructuringLog];
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style K fill:#ace,stroke:#333,stroke-width:2px
    style L fill:#ace,stroke:#333,stroke-width:2px
    style M fill:#ace,stroke:#333,stroke-width:2px
    style SC fill:#ace,stroke:#333,stroke-width:2px
    style N fill:#ace,stroke:#333,stroke-width:2px
    style O fill:#ace,stroke:#333,stroke-width:2px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Constant Buffer Structuring Data Flow**
Sources:
* [Spirv/ConstantBuffers/AccessModelBuilder.cs:14-14]()
* [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/PlanBuilder.cs:10-10]()
* [Spirv/ConstantBuffers/ModuleRewriter.cs:10-10]()
* [Spirv/ConstantBuffers/StructuringContext.cs:10-18]()
* [Spirv/Analysis/ModuleShape.cs:37-37]()
* [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]()
* [Spirv/ConstantBuffers/SlotExpressionDecomposer.cs:10-10]()
* [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]()

---

