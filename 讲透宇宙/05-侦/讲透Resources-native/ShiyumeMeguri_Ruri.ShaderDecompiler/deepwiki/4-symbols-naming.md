<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · page 4 Symbols & Naming · fetched 2026-11-16 -->

# Symbols & Naming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Naming/BlockMemberNamePlanner.cs](Pipeline/Naming/BlockMemberNamePlanner.cs)

</details>



This page provides a high-level overview of how `Ruri.ShaderDecompiler` handles symbols and naming. The decompilation process often involves recovering meaningful names for shader resources and variables, which can be lost or obfuscated during compilation. This section describes the engine-supplied symbol tables that inform this process and the strategies employed to plan and sanitize names for the decompiled output.

The codebase leverages symbol information, when available, to produce more readable and accurate decompiled shader code. When symbol information is absent or incomplete, robust naming strategies are used to generate sensible identifiers and avoid conflicts.

## Symbol Table Model

The `Ruri.ShaderDecompiler` uses a structured model to represent shader symbols and parameters, primarily derived from engine-supplied metadata. This model is crucial for understanding the original intent of shader resources, such as constant buffers, textures, samplers, UAVs, and descriptor sets. The core components of this model include `SerializedProgramData`, `ShaderParamType`, and `ShaderResourceType`, which collectively describe the various types of symbols and parameters encountered during decompilation. These structures allow the decompiler to map low-level SPIR-V constructs back to their higher-level, named counterparts.

For details, see [Symbol Table Model](#4.1).

Sources:
- [Ruri.ShaderTools.Spirv.SymbolInjection/DescriptorBindingInfo.cs]()
- [Ruri.ShaderTools.Spirv.SymbolInjection/MemberNamePatch.cs]()
- [Ruri.ShaderTools.Spirv.SymbolInjection/ResourceNamePatch.cs]()
- [Ruri.ShaderTools.Spirv.SymbolInjection/SpirvModule.cs]()
- [Ruri.ShaderTools/ShaderParamType.cs]()
- [Ruri.ShaderTools/ShaderResourceType.cs]()
- [Ruri.ShaderTools/SerializedProgramData.cs]()

## Name Planning

Name planning is a critical phase where the decompiler decides on the final names for resources and block members in the output HLSL/GLSL. This involves several steps, including sanitization of identifiers and the generation of placeholder names when original names are unavailable or ambiguous. Key components in this process are `ResourceNamePlanner` and `BlockMemberNamePlanner`, which are responsible for assigning names to resources and individual members within constant buffers, respectively. The `HlslIdentifier` utility plays a vital role in ensuring that all generated names conform to HLSL syntax rules and in creating informative placeholders.

The `BlockMemberNamePlanner` [Pipeline/Naming/BlockMemberNamePlanner.cs:9-26]() prioritizes naming sources in the following order:
1. Engine symbol at a specific byte offset.
2. Existing member name in the module (after sanitization).
3. A placeholder indicating the name was stripped, such as `SymbolStripped_<offset>`.

A deduplication pass then resolves any naming collisions that might arise from different sources collapsing to the same identifier, appending an offset suffix to ensure uniqueness [Pipeline/Naming/BlockMemberNamePlanner.cs:124-127]().

### Diagram: Block Member Naming Priority
```mermaid
graph TD
    A["Start BlockMemberNamePlanner"] --> B{{"Has Engine Symbol at Offset?"}};
    B -- "Yes" --> C["Use Engine Symbol Name"];
    B -- "No" --> D{{"Has Module Member Name?"}};
    D -- "Yes" --> E["Sanitize Module Member Name"];
    D -- "No" --> F["Generate Placeholder Name (e.g., SymbolStripped_&lt;offset&gt;)"];
    C --> G["Sanitize Candidate Name"];
    E --> G;
    F --> G;
    G --> H{{"Is Name Unique in Block?"}};
    H -- "Yes" --> I["Assign Final Name"];
    H -- "No" --> J["Disambiguate with Offset Suffix"];
    J --> I;
    I --> K["Add MemberNamePatch"];
    K --> L["End"];
```
Sources:
- [Pipeline/Naming/BlockMemberNamePlanner.cs:9-26]()
- [Pipeline/Naming/BlockMemberNamePlanner.cs:107-127]()

For details, see [Name Planning](#4.2).

Sources:
- [Pipeline/Naming/BlockMemberNamePlanner.cs:1-213]()
- [Pipeline/Naming/HlslIdentifier.cs]()
- [Pipeline/Naming/ResourceNamePlanner.cs]()

---

