<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · extra page Structuring Stage Pipeline · fetched 2026-11-16 -->

# Structuring Stage Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/DecompilePipeline.cs](Pipeline/DecompilePipeline.cs)
- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)

</details>



The constant buffer structuring pipeline is a series of ten passes designed to reconstruct typed structures from flat SPIR-V constant buffers. This process is crucial for generating readable and semantically correct HLSL/GLSL code, as compilers often flatten complex data structures into linear memory layouts. The pipeline operates on the SPIR-V module, progressively refining its representation of constant buffer data.

The overall constant buffer structuring process is orchestrated by the `ConstantBufferStructurer` class [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21](), which is invoked during the `DecompileStage.ConstantBufferStructuring` stage of the main decompilation pipeline [Pipeline/DecompilePipeline.cs:66-67](). The `Rewrite` method [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:30-30]() of `ConstantBufferStructurer` executes the sequence of passes.

## Pipeline Stages

The ten passes, implemented as separate classes within the `Spirv/ConstantBuffers/Stages` namespace, are executed sequentially. Each pass takes the SPIR-V module and a `StructuringContext` as input, modifying the context or the module itself.

```mermaid
graph TD
    A[Start] --> B{Shape Scan};
    B --> C{Symbol Buffer Match};
    C --> D{Access Admission};
    D --> E{Layout};
    E --> F{Member Type};
    F --> G{Block Type Emit};
    G --> H{Retarget};
    H --> I{Prune};
    I --> J{Aliased Binding Merge};
    J --> K[End];

    subgraph Constant Buffer Structuring Pipeline
        B(Spirv/ConstantBuffers/Stages/ShapeScan.cs)
        C(Spirv/ConstantBuffers/Stages/SymbolBufferMatch.cs)
        D(Spirv/ConstantBuffers/Stages/AccessAdmission.cs)
        E(Spirv/ConstantBuffers/Stages/Layout.cs)
        F(Spirv/ConstantBuffers/Stages/MemberType.cs)
        G(Spirv/ConstantBuffers/Stages/BlockTypeEmit.cs)
        H(Spirv/ConstantBuffers/Stages/Retarget.cs)
        I(Spirv/ConstantBuffers/Stages/Prune.cs)
        J(Spirv/ConstantBuffers/Stages/AliasedBindingMerge.cs)
    end
```
**Diagram: Constant Buffer Structuring Pipeline Overview**

Sources:
- [Pipeline/DecompilePipeline.cs:66-67]()
- [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21]()
- [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:30-30]()

### 1. Shape Scan (`ShapeScan.Apply`)

This initial pass analyzes the SPIR-V module to identify all constant buffer blocks and their internal structure. It populates the `StructuringContext` with information about the original, compiler-generated layout of these blocks. This includes identifying the types of members within the blocks and their byte offsets.

Sources:
- [Spirv/ConstantBuffers/Stages/ShapeScan.cs]()

### 2. Symbol Buffer Match (`SymbolBufferMatch.Apply`)

The `SymbolBufferMatch` pass attempts to match the identified constant buffer blocks with external symbol information provided by the `SerializedProgramData` [Pipeline/DecompilePipeline.cs:48-48](). This is where engine-specific knowledge about buffer names and their contents is integrated. It tries to associate SPIR-V `OpTypeStruct` definitions with known constant buffer names and their corresponding `ConstantBufferParameter` entries.

Sources:
- [Pipeline/DecompilePipeline.cs:48-48]()
- [Spirv/ConstantBuffers/Stages/SymbolBufferMatch.cs]()

### 3. Access Admission (`AccessAdmission.Apply`)

This pass determines which constant buffer members are actually accessed within the shader. It analyzes `OpAccessChain` instructions to build an `AccessModel` for each block [Spirv/ConstantBuffers/AccessModel.cs:10-10](). Only members that are read from or written to are considered for structuring. This helps in pruning unused members and simplifying the resulting structures.

Sources:
- [Spirv/ConstantBuffers/AccessModel.cs:10-10]()
- [Spirv/ConstantBuffers/Stages/AccessAdmission.cs]()

### 4. Layout (`Layout.Apply`)

The `Layout` pass is responsible for planning the new, structured layout of the constant buffers. It uses the `BlockLayoutBuilder` [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]() to propose a more semantically meaningful arrangement of members, potentially grouping related scalar values into vectors or matrices, and identifying nested structures. This pass aims to reverse the flattening performed by the compiler.

Sources:
- [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
- [Spirv/ConstantBuffers/Stages/Layout.cs]()

### 5. Member Type (`MemberType.Apply`)

This pass refines the types of individual members within the proposed structured blocks. Based on the layout plan and access patterns, it assigns appropriate SPIR-V types (e.g., `OpTypeFloat`, `OpTypeVector`, `OpTypeMatrix`) to each member. This is a critical step in ensuring type correctness for the emitted HLSL/GLSL.

Sources:
- [Spirv/ConstantBuffers/Stages/MemberType.cs]()

### 6. Block Type Emit (`BlockTypeEmit.Apply`)

The `BlockTypeEmit` pass generates new `OpTypeStruct` instructions in the SPIR-V module for the structured constant buffers. These new types reflect the planned layout and member types. It effectively creates the new, higher-level data structures that will be used in the decompiled source.

Sources:
- [Spirv/ConstantBuffers/Stages/BlockTypeEmit.cs]()

### 7. Retarget (`Retarget.Apply`)

This pass modifies the SPIR-V instructions to use the newly emitted structured types. Specifically, it retargets `OpAccessChain` instructions that previously accessed flat memory regions to now access the members of the newly defined structured types. This involves updating `ResultId`s and operand lists to reflect the new type hierarchy.

Sources:
- [Spirv/ConstantBuffers/Stages/Retarget.cs]()

### 8. Prune (`Prune.Apply`)

The `Prune` pass removes any now-unused SPIR-V instructions or types that were part of the original, flat constant buffer representation. This includes old `OpTypeStruct` definitions and potentially `OpVariable` declarations that are no longer referenced after retargeting. This step cleans up the module and reduces its size.

Sources:
- [Spirv/ConstantBuffers/Stages/Prune.cs]()

### 9. Aliased Binding Merge (`AliasedBindingMerge.Apply`)

This final structuring pass handles cases where multiple descriptor bindings might refer to the same underlying constant buffer data. It merges these aliased bindings into a single, canonical representation, ensuring that the decompiled output correctly reflects the shared memory. This is particularly relevant for optimizing resource usage.

Sources:
- [Spirv/ConstantBuffers/Stages/AliasedBindingMerge.cs]()

## Data Flow and Key Classes

The `StructuringContext` [Spirv/ConstantBuffers/StructuringContext.cs:10-10]() is central to the entire pipeline, acting as a mutable container for all intermediate state and decisions made by the passes.

```mermaid
graph TD
    A[SpirvModule] --> B(ShapeScan.Apply);
    B --> C(StructuringContext);
    C --> D(SymbolBufferMatch.Apply);
    D --> E(AccessAdmission.Apply);
    E --> F(Layout.Apply);
    F --> G(MemberType.Apply);
    G --> H(BlockTypeEmit.Apply);
    H --> I(Retarget.Apply);
    I --> J(Prune.Apply);
    J --> K(AliasedBindingMerge.Apply);
    K --> L[Modified SpirvModule];

    subgraph Input
        A
    end

    subgraph Output
        L
    end

    subgraph Intermediate State
        C
    end

    subgraph Passes
        B
        D
        E
        F
        G
        H
        I
        J
        K
    end

    style C fill:#fff,stroke:#333,stroke-width:2px
```
**Diagram: Data Flow through Structuring Pipeline**

Key classes involved in the structuring process include:

*   `ConstantBufferStructurer`: Orchestrates the execution of all structuring passes [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21]().
*   `StructuringContext`: Holds the mutable state throughout the structuring process, including `PlanModel`s, `AccessModel`s, and mappings between original and new SPIR-V IDs [Spirv/ConstantBuffers/StructuringContext.cs:10-10]().
*   `AccessModel`: Represents the access patterns to a constant buffer, detailing which byte offsets are read or written [Spirv/ConstantBuffers/AccessModel.cs:10-10]().
*   `BlockLayoutBuilder`: Proposes a structured layout for a constant buffer based on access patterns and symbol information [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]().
*   `PlanModel`: Stores the proposed new structure for a constant buffer, including its members, their types, and offsets [Spirv/ConstantBuffers/PlanModel.cs:10-10]().
*   `FlatAccessChainParser`: Used by `AccessAdmission` to analyze `OpAccessChain` instructions and determine byte offsets [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]().
*   `ComponentReadProbe`: Helps in determining the specific components (e.g., x, y, z, w) of a vector that are accessed [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]().

After the `ConstantBufferStructuring` stage, the `BlockMemberNamePlanner` [Pipeline/Naming/BlockMemberNamePlanner.cs:27-28]() uses the resolved block names from the structurer to plan names for individual members within the structured constant buffers. This ensures that the emitted HLSL/GLSL uses meaningful names for struct fields.

Sources:
- [Spirv/ConstantBuffers/AccessModel.cs:10-10]()
- [Spirv/ConstantBuffers/BlockLayoutBuilder.cs:10-10]()
- [Spirv/ConstantBuffers/ComponentReadProbe.cs:10-10]()
- [Spirv/ConstantBuffers/ConstantBufferStructurer.cs:19-21]()
- [Spirv/ConstantBuffers/FlatAccessChainParser.cs:10-10]()
- [Spirv/ConstantBuffers/PlanModel.cs:10-10]()
- [Spirv/ConstantBuffers/StructuringContext.cs:10-10]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:27-28]()

---

