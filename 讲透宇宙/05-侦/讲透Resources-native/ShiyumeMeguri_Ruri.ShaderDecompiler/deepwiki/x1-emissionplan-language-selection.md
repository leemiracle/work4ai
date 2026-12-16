<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · extra page EmissionPlan & Language Selection · fetched 2026-11-16 -->

# EmissionPlan & Language Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Backend/EmissionPlan.cs](Pipeline/Backend/EmissionPlan.cs)
- [Pipeline/Backend/EmitLanguageSelector.cs](Pipeline/Backend/EmitLanguageSelector.cs)
- [Pipeline/Backend/EntryPointResolver.cs](Pipeline/Backend/EntryPointResolver.cs)

</details>



This page details the `EmissionPlan` class, which encapsulates all decisions required by the backend for source code emission that are not directly derivable from the SPIR-V module itself. It also covers the `EmitLanguageSelector` responsible for determining the target language (HLSL or GLSL) and the `EntryPointResolver` for identifying the correct entry point within a SPIR-V module.

## EmissionPlan

The `EmissionPlan` class [Pipeline/Backend/EmissionPlan.cs:39-50]() serves as a blueprint for the source code emission process. It holds critical information that guides the `SpirvCrossDriver` (covered in 2.3.2. SpirvCrossDriver) in generating the final shader source. This information includes the target `EmitLanguage`, vertex attribute semantics for HLSL, details about flattened constant buffers, the selected entry point, and the target shader model.

```mermaid
classDiagram
    class EmissionPlan {
        +EmitLanguage Language
        +List~VertexAttributeSemantic~ VertexAttributes
        +List~FlattenedBlock~ FlattenedBlocks
        +EntryPointSelection EntryPoint
        +uint ShaderModel
    }
    class EmitLanguage {
        <<enum>>
        Hlsl
        Glsl
    }
    class VertexAttributeSemantic {
        +uint Location
        +string Semantic
    }
    class FlattenedBlock {
        +uint VariableId
        +uint StructTypeId
        +IReadOnlyList~uint~ AuthoredMembers
    }
    class EntryPointSelection {
        +PipelineStage Stage
        +string? Name
        +uint ExecutionModel
    }

    EmissionPlan --> EmitLanguage : "has"
    EmissionPlan --> VertexAttributeSemantic : "contains many"
    EmissionPlan --> FlattenedBlock : "contains many"
    EmissionPlan --> EntryPointSelection : "has one"
```
Title: EmissionPlan Class Diagram
Sources: [Pipeline/Backend/EmissionPlan.cs:39-50]()

### EmitLanguage

The `EmitLanguage` enum [Pipeline/Backend/EmissionPlan.cs:8-12]() specifies whether the shader module should be emitted as HLSL or GLSL. HLSL is the primary target, but GLSL is used for specific cases where the `spirv-cross` HLSL backend lacks support, such as ray-tracing, mesh, or buffer-device-address modules.

Sources: [Pipeline/Backend/EmissionPlan.cs:8-12]()

### VertexAttributeSemantic

The `VertexAttributeSemantic` record struct [Pipeline/Backend/EmissionPlan.cs:15]() defines a single vertex input. It stores the SPIR-V `Location` of the attribute and the D3D `Semantic` string it must declare in HLSL. This is crucial for correctly mapping vertex inputs in HLSL. For GLSL, this list remains empty as GLSL handles vertex locations differently and does not flatten blocks.

Sources: [Pipeline/Backend/EmissionPlan.cs:15]()

### FlattenedBlock

The `FlattenedBlock` record struct [Pipeline/Backend/EmissionPlan.cs:29]() describes a constant buffer that the backend will flatten. Flattening means that every member within the block will be spelled as `<variable>_<member>`. The `AuthoredMembers` list contains the SPIR-V IDs of members whose original names (symbols) were recovered. These members will have their bare symbols restored in the emitted text. Members not in this list will retain the `<variable>_<member>` naming convention, as their names are generated placeholders. This mechanism is specific to HLSL, as GLSL does not flatten blocks.

Sources: [Pipeline/Backend/EmissionPlan.cs:29]()

### EntryPointSelection

The `EntryPointSelection` record struct [Pipeline/Backend/EntryPointResolver.cs:6]() identifies the specific entry point to be emitted. It includes the `PipelineStage` (e.g., vertex, fragment), the optional `Name` of the entry point, and its SPIR-V `ExecutionModel`. The `ExecutionModel` is important for the backend to disambiguate entry points, especially when a module contains multiple.

Sources: [Pipeline/Backend/EntryPointResolver.cs:6]()

## Language Selection

The `EmitLanguageSelector` class [Pipeline/Backend/EmitLanguageSelector.cs:29]() is responsible for determining the appropriate `EmitLanguage` (HLSL or GLSL) for a given SPIR-V module and its entry point. This decision is made early in the pipeline to avoid attempting HLSL emission for modules that are inherently incompatible with the `spirv-cross` HLSL backend.

The selection logic prioritizes HLSL but falls back to GLSL if the module declares features that the `spirv-cross` HLSL backend cannot handle. These features include:

*   **Ray-tracing, task, or mesh execution models**: Their built-ins lack HLSL representation in the backend [Pipeline/Backend/EmitLanguageSelector.cs:43-51]().
*   **Inline ray tracing (ray query)**: This capability, usable from any stage, causes failures deep within constant emission when attempted with the HLSL backend [Pipeline/Backend/EmitLanguageSelector.cs:80-85]().
*   **Physical addressing model (buffer device address)**: The HLSL backend explicitly refuses modules using this model [Pipeline/Backend/EmitLanguageSelector.cs:95-99](). This is a common scenario for ray-traced reflections.

The `Select` method [Pipeline/Backend/EmitLanguageSelector.cs:40]() orchestrates this decision by checking if the `PipelineStage` requires GLSL via `StageNeedsGlsl` [Pipeline/Backend/EmitLanguageSelector.cs:43-51]() or if the SPIR-V binary declares a GLSL-only feature via `DeclaresGlslOnlyFeature` [Pipeline/Backend/EmitLanguageSelector.cs:54-110]().

The `DeclaresGlslOnlyFeature` method [Pipeline/Backend/EmitLanguageSelector.cs:54-110]() performs a lightweight scan of the SPIR-V binary's header section. It directly reads raw words to identify `OpCapability`, `OpExtension`, and `OpMemoryModel` instructions. This scan is optimized to stop as soon as an `OpEntryPoint` is encountered, as all relevant declarations for language selection are guaranteed to appear before the first entry point.

```mermaid
graph TD
    A[Start Language Selection] --> B{EntryPointSelection.Stage requires GLSL?};
    B -- Yes --> C[EmitLanguage.Glsl];
    B -- No --> D{SPIR-V Declares GLSL-Only Feature?};
    D -- Yes --> C;
    D -- No --> E[EmitLanguage.Hlsl];
    C --> F[End Language Selection];
    E --> F;

    subgraph StageNeedsGlsl(Stage Needs GLSL)
        direction LR
        SG1[PipelineStage.RayGeneration] --> SG_OR;
        SG2[PipelineStage.Intersection] --> SG_OR;
        SG3[PipelineStage.AnyHit] --> SG_OR;
        SG4[PipelineStage.ClosestHit] --> SG_OR;
        SG5[PipelineStage.Miss] --> SG_OR;
        SG6[PipelineStage.Callable] --> SG_OR;
        SG7[PipelineStage.Task] --> SG_OR;
        SG8[PipelineStage.Mesh] --> SG_OR;
        SG_OR{Any of these?} --> B_Yes[Yes];
    end

    subgraph DeclaresGlslOnlyFeature(Declares GLSL-Only Feature)
        direction LR
        DF1[Scan SPIR-V Header] --> DF2{OpCapability: RayQueryProvisionalKhr or RayQueryKhr?};
        DF2 -- Yes --> D_Yes[Yes];
        DF2 -- No --> DF3{OpExtension: SPV_KHR_ray_query?};
        DF3 -- Yes --> D_Yes;
        DF3 -- No --> DF4{OpMemoryModel: Not AddressingModelLogical?};
        DF4 -- Yes --> D_Yes;
        DF4 -- No --> DF5{OpEntryPoint encountered?};
        DF5 -- Yes --> D_No[No];
        DF5 -- No --> DF1;
    end
```
Title: EmitLanguageSelector Logic Flow
Sources: [Pipeline/Backend/EmitLanguageSelector.cs:40](), [Pipeline/Backend/EmitLanguageSelector.cs:43-51](), [Pipeline/Backend/EmitLanguageSelector.cs:54-110]()

## EntryPointResolver

The `EntryPointResolver` class [Pipeline/Backend/EntryPointResolver.cs:17]() is responsible for identifying the correct entry point within a SPIR-V module to be used for decompilation. It prioritizes a `preferredName` provided by the engine symbols. If no preferred name is given or found, it falls back to the first entry point declared in the module.

The `Resolve` method [Pipeline/Backend/EntryPointResolver.cs:18-44]() parses the SPIR-V module using `SpirvModule.Parse` [Pipeline/Backend/EntryPointResolver.cs:20]() and iterates through its instructions. It specifically looks for `OpEntryPoint` instructions [Pipeline/Backend/EntryPointResolver.cs:24](). For each `OpEntryPoint`, it extracts the `execution-model` and the entry point `name`. It then creates an `EntryPointSelection` object [Pipeline/Backend/EntryPointResolver.cs:33]() using `ShaderStageClassifier.FromExecutionModel` to determine the `PipelineStage`.

If a `preferredName` is provided and matches an entry point's name, that `EntryPointSelection` is immediately returned [Pipeline/Backend/EntryPointResolver.cs:37-39](). Otherwise, the first encountered entry point is stored and returned if no preferred name match is found. If no entry points are found at all, a default `EntryPointSelection` with `PipelineStage.Unknown` is returned [Pipeline/Backend/EntryPointResolver.cs:42-44]().

```mermaid
graph TD
    A[Start EntryPointResolver.Resolve] --> B{SpirvModule.Parse(spirv)};
    B --> C{Initialize first = null};
    C --> D{Iterate SpirvModule.Instructions};
    D -- For each instruction --> E{Is OpEntryPoint and valid?};
    E -- No --> D;
    E -- Yes --> F[Extract execution-model and name];
    F --> G[Create EntryPointSelection candidate];
    G --> H{Is first null?};
    H -- Yes --> I[Set first = candidate];
    H -- No --> J[Continue];
    I --> J;
    J --> K{preferredName is not null/empty AND name matches preferredName?};
    K -- Yes --> L[Return candidate];
    K -- No --> D;
    D -- End of instructions --> M{Is first null?};
    M -- Yes --> N[Return new EntryPointSelection(Unknown, preferredName, 0)];
    M -- No --> O[Return first];
```
Title: EntryPointResolver Logic Flow
Sources: [Pipeline/Backend/EntryPointResolver.cs:18-44](), [Pipeline/Backend/EntryPointResolver.cs:20](), [Pipeline/Backend/EntryPointResolver.cs:24](), [Pipeline/Backend/EntryPointResolver.cs:33](), [Pipeline/Backend/EntryPointResolver.cs:37-39](), [Pipeline/Backend/EntryPointResolver.cs:42-44]()

---

