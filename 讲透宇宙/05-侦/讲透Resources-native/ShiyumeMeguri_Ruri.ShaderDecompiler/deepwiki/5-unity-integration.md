<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · page 5 Unity Integration · fetched 2026-11-16 -->

# Unity Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ShaderDecompilerSettings.cs](ShaderDecompilerSettings.cs)
- [Unity/ShaderLab/ShaderLabWriter.cs](Unity/ShaderLab/ShaderLabWriter.cs)
- [Unity/ShaderLab/VariantChainWriter.cs](Unity/ShaderLab/VariantChainWriter.cs)

</details>



This page provides a high-level overview of how Ruri.ShaderDecompiler integrates with Unity's shader ecosystem. It covers the handling of Unity-specific metadata, the decoding of SMOL-V (Unity's custom SPIR-V format), and the reassembly of decompiled shader code into ShaderLab source files. The process involves extracting Unity's internal shader data, converting its bytecode, and then structuring the output to conform to the ShaderLab syntax, including managing shader variants and their associated keywords.

For detailed technical information on each sub-topic, please refer to the linked child pages.

## Unity Metadata & SMOL-V

Unity shaders are distributed with extensive metadata that describes their structure, properties, and variants. Ruri.ShaderDecompiler processes this `UnityShaderMetadata` to understand the original shader's intent. A key aspect of Unity's shader compilation is its use of SMOL-V, a custom wrapper around SPIR-V bytecode. The decompiler includes functionality to decode this SMOL-V format back into standard SPIR-V, which can then be processed by the core decompilation pipeline. This stage also involves understanding `UnityVertexAttributeOrder` semantics to correctly map vertex inputs.

For details, see [Unity Metadata & SMOL-V](#5.1).

Sources:
- [Unity/ShaderLab/VariantChainWriter.cs:28-31]()
- [Unity/ShaderLab/ShaderLabWriter.cs:25-26]()
- [Unity/ShaderLab/ShaderLabWriter.cs:46-47]()
- [Unity/ShaderLab/ShaderLabWriter.cs:54-55]()
- [Unity/ShaderLab/ShaderLabWriter.cs:102-103]()
- [Unity/ShaderLab/ShaderLabWriter.cs:128-130]()

## ShaderLab Writer

The `ShaderLabWriter` is responsible for reassembling the decompiled shader components into a human-readable ShaderLab (`.shader`) file. This involves rendering properties, subshaders, and passes, while adhering to the specific syntax and structure of ShaderLab. It leverages helper classes like `IndentedWriter` for formatting, `ShaderLabDeclarations` for generating property and tag declarations, and `RenderStateFormatter` for translating Unity's internal render state into ShaderLab commands. The `ShaderLabWriter` can either embed all variant code directly into the `.shader` file or split it into separate `.hlsl` files for better manageability, especially for complex shaders with many variants.

For details, see [ShaderLab Writer](#5.2).

```mermaid
graph TD
    A[UnityShaderMetadata] --> B{ShaderLabWriter.Render};
    B --> C[IndentedWriter];
    B --> D[VariantFileSet];
    C -- "Writes Shader Header" --> E[Shader "Name" {];
    E --> F{WriteProperties};
    F --> G[UnitySerializedProperties];
    G --> H[ShaderLabDeclarations.BuildProperty];
    H --> I[Properties { ... }];
    I --> J{WriteSubShader};
    J --> K[UnitySerializedSubShader];
    K --> L[ShaderLabDeclarations.WriteTags];
    K --> M{WritePass};
    M --> N[UnitySerializedPass];
    N --> O[RenderStateFormatter.BuildCommands];
    N --> P[VariantChainWriter.WriteProgram];
    P --> Q[HLSLPROGRAM ... ENDHLSL];
    Q --> R[ShaderLabDocument];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style P fill:#ace,stroke:#333,stroke-width:2px;
    style R fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: ShaderLab Document Generation Flow**

Sources:
- [Unity/ShaderLab/ShaderLabWriter.cs:22-23]()
- [Unity/ShaderLab/ShaderLabWriter.cs:25-26]()
- [Unity/ShaderLab/ShaderLabWriter.cs:46-47]()
- [Unity/ShaderLab/ShaderLabWriter.cs:54-55]()
- [Unity/ShaderLab/ShaderLabWriter.cs:77-78]()
- [Unity/ShaderLab/ShaderLabWriter.cs:88-90]()
- [Unity/ShaderLab/ShaderLabWriter.cs:110-111]()
- [Unity/ShaderLab/ShaderLabWriter.cs:153-159]()
- [Unity/ShaderLab/ShaderLabWriter.cs:163-167]()
- [Unity/ShaderLab/ShaderLabWriter.cs:171-172]()

## Variant Chains & File Splitting

Unity shaders often contain multiple variants, each compiled for a specific combination of keywords. The `VariantChainWriter` is crucial for organizing these variants within the ShaderLab output. It constructs the `HLSLPROGRAM` block, including pragmas, the keyword universe declaration (`#pragma multi_compile_local`), and a series of preprocessor `#if / #elif / #else` chains. These chains ensure that only the relevant shader body is compiled for a given variant. The system also supports splitting these variant bodies into separate `.hlsl` files, which is particularly useful for large shaders with many variants to improve editor performance and readability. The `VariantFileSet` manages these split files.

For details, see [Variant Chains & File Splitting](#5.3).

```mermaid
graph TD
    A[UnitySerializedPass] --> B{VariantChainWriter.WriteProgram};
    B --> C[IndentedWriter];
    B --> D[List<string> KeywordNames];
    B --> E[VariantFileSet];

    C -- "Writes HLSLPROGRAM" --> F[HLSLPROGRAM];
    F -- "Pragmas" --> G["#pragma target 5.0", "#pragma use_dxc", "#include 'HLSLSupport.cginc'"];
    F -- "Entry Point Pragmas" --> H[#pragma vertex EntryPointName, #pragma fragment EntryPointName];
    F -- "Keyword Declarations" --> I[#pragma multi_compile_local _ KEYWORD_A, #pragma multi_compile_local _ KEYWORD_B];

    F -- "Iterates Program Slots" --> J{VariantChainWriter.WriteStage};
    J --> K[Stage: "Vertex"];
    J --> L[#ifdef SHADER_STAGE_VERTEX];
    L --> M{Group SubPrograms by Keyword Set};
    M --> N[#if KEYWORD_A && !KEYWORD_B];
    N --> O[WriteVariantHeader];
    N --> P[WriteBody];
    P -- "Includes decompiled HLSL" --> Q[Decompiled HLSL for Variant 1];
    N --> R[#elif !KEYWORD_A && KEYWORD_B];
    R --> S[Decompiled HLSL for Variant 2];
    N --> T[#else];
    T --> U[Decompiled HLSL for Catch-All Variant];
    L --> V[#endif];
    F -- "Writes ENDHLSL" --> W[ENDHLSL];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#ace,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#ace,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#ace,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style P fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: Variant Chain Writing Process**

Sources:
- [Unity/ShaderLab/VariantChainWriter.cs:3-22]()
- [Unity/ShaderLab/VariantChainWriter.cs:25-31]()
- [Unity/ShaderLab/VariantChainWriter.cs:33-77]()
- [Unity/ShaderLab/VariantChainWriter.cs:107-114]()
- [Unity/ShaderLab/VariantChainWriter.cs:127-133]()
- [Unity/ShaderLab/VariantChainWriter.cs:144-157]()
- [ShaderDecompilerSettings.cs:24-35]()

---

