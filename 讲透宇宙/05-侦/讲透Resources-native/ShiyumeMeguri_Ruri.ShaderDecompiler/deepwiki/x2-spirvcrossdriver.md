<!-- source: DeepWiki mcp.deepwiki.com · repo ShiyumeMeguri/Ruri.ShaderDecompiler · extra page SpirvCrossDriver · fetched 2026-11-16 -->

# SpirvCrossDriver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Pipeline/Backend/SpirvCrossDriver.cs](Pipeline/Backend/SpirvCrossDriver.cs)

</details>



The `SpirvCrossDriver` [Pipeline/Backend/SpirvCrossDriver.cs:24-24]() class is responsible for orchestrating the native `spirv-cross` library to convert SPIR-V bytecode into human-readable HLSL or GLSL source code. It acts as a bridge between the internal `Ruri.ShaderDecompiler` representation and the `spirv-cross` C ABI, configuring the compilation process based on an `EmissionPlan` [Pipeline/Backend/SpirvCrossDriver.cs:11-12]() rather than patching the output afterward.

The driver's primary role is to supply `spirv-cross` with information that cannot be directly expressed within the SPIR-V module itself, such as vertex input semantics and backend-specific compilation options. It also handles the restoration of authored member names in HLSL output, which `spirv-cross` might otherwise flatten.

## Spirv-Cross Lifecycle

The `Emit` method [Pipeline/Backend/SpirvCrossDriver.cs:37-134]() encapsulates the entire lifecycle of interacting with the `spirv-cross` native library. This involves creating a context, parsing the SPIR-V, creating a compiler instance, configuring compiler options, and finally compiling the SPIR-V into source code.

The process is as follows:

1.  **Context Creation**: A `spvc_context` is created using `Api.ContextCreate` [Pipeline/Backend/SpirvCrossDriver.cs:51-53](). This context manages all subsequent `spirv-cross` operations.
2.  **SPIR-V Parsing**: The input SPIR-V bytecode (`ReadOnlySpan<byte> spirv`) is parsed into a `spvc_parsed_ir` using `Api.ContextParseSpirv` [Pipeline/Backend/SpirvCrossDriver.cs:59-64]().
3.  **Compiler Creation**: A `spvc_compiler` is instantiated from the parsed IR, specifying either `CrossBackend.Hlsl` or `CrossBackend.Glsl` based on the `EmissionPlan.Language` [Pipeline/Backend/SpirvCrossDriver.cs:67-71]().
4.  **Compiler Options Configuration**:
    *   A `spvc_compiler_options` object is created [Pipeline/Backend/SpirvCrossDriver.cs:81-84]().
    *   For HLSL, `HlslShaderModel` is set from `plan.ShaderModel` [Pipeline/Backend/SpirvCrossDriver.cs:89-89]() and `ForceZeroInitializedVariables` is enabled [Pipeline/Backend/SpirvCrossDriver.cs:90-90]().
    *   For GLSL, `GlslVersion` is set to `VulkanGlslVersion` (460) [Pipeline/Backend/SpirvCrossDriver.cs:94-94]() and `GlslVulkanSemantics` is enabled [Pipeline/Backend/SpirvCrossDriver.cs:95-95]().
    *   These options are then installed into the compiler [Pipeline/Backend/SpirvCrossDriver.cs:98-101]().
5.  **Entry Point Setting**: If the `EmissionPlan` specifies an entry point name, it is set on the compiler using `Api.CompilerSetEntryPoint` [Pipeline/Backend/SpirvCrossDriver.cs:103-106]().
6.  **Compilation**: The `Api.CompilerCompile` function is called to generate the source code [Pipeline/Backend/SpirvCrossDriver.cs:108-111]().
7.  **Error Handling**: Throughout the process, `Fail` [Pipeline/Backend/SpirvCrossDriver.cs:151-158]() is called to capture any `spirv-cross` error messages.
8.  **Context Destruction**: Finally, the `spvc_context` is destroyed in a `finally` block to release native resources [Pipeline/Backend/SpirvCrossDriver.cs:129-133]().

```mermaid
graph TD
    A[SpirvCrossDriver.Emit(spirv, plan)] --> B{ContextCreate};
    B -- Success --> C{ContextParseSpirv};
    C -- Success --> D{ContextCreateCompiler};
    D -- Success --> E{Configure Compiler Options};
    E --> F{AddVertexAttributeRemap (HLSL only)};
    F --> G{Set Entry Point};
    G --> H{CompilerCompile};
    H -- Success --> I[Marshal.PtrToStringUTF8];
    I --> J{RestoreAuthoredMembers (HLSL only)};
    J -- Success --> K[Return Generated Source];
    B -- Failure --> L[Fail(context)];
    C -- Failure --> L;
    D -- Failure --> L;
    E -- Failure --> L;
    H -- Failure --> L;
    J -- Failure --> L;
    L --> M[Set LastFailure];
    M --> N[Return null];
    K --> O[ContextDestroy];
    N --> O;
```
**Diagram: SpirvCrossDriver.Emit Workflow**
Sources: [Pipeline/Backend/SpirvCrossDriver.cs:37-134]()

## HLSL/GLSL Options

The `SpirvCrossDriver` configures `spirv-cross` with specific options depending on the target language specified in the `EmissionPlan` [Pipeline/Backend/SpirvCrossDriver.cs:87-96]().

### HLSL Options

For HLSL, the following options are set:
*   `CompilerOption.HlslShaderModel`: Set to the `plan.ShaderModel` [Pipeline/Backend/SpirvCrossDriver.cs:89-89]().
*   `CompilerOption.ForceZeroInitializedVariables`: Enabled to ensure variables are zero-initialized [Pipeline/Backend/SpirvCrossDriver.cs:90-90]().

### GLSL Options

For GLSL, the driver targets a modern Vulkan-compatible GLSL version:
*   `CompilerOption.GlslVersion`: Set to `VulkanGlslVersion` (460) [Pipeline/Backend/SpirvCrossDriver.cs:94-94](). This ensures compatibility with advanced features like ray tracing and buffer device addresses.
*   `CompilerOption.GlslVulkanSemantics`: Enabled to ensure Vulkan semantics are used [Pipeline/Backend/SpirvCrossDriver.cs:95-95]().

Sources: [Pipeline/Backend/SpirvCrossDriver.cs:87-96]()

## Vertex Attribute Remap

When targeting HLSL, `spirv-cross` needs to be informed about the mapping of vertex input locations to their corresponding HLSL semantics. This is crucial for correct vertex shader input declaration.

The `AddVertexAttributeRemap` method [Pipeline/Backend/SpirvCrossDriver.cs:137-149]() iterates through the `plan.VertexAttributes` [Pipeline/Backend/SpirvCrossDriver.cs:75-78]() and for each `VertexAttributeSemantic`:
1.  It converts the `Semantic` string to a null-terminated byte array [Pipeline/Backend/SpirvCrossDriver.cs:139-142]().
2.  It creates an `HlslVertexAttributeRemap` entry with the `Location` and the prepared `Semantic` [Pipeline/Backend/SpirvCrossDriver.cs:144-144]().
3.  It calls `Api.CompilerHlslAddVertexAttributeRemap` [Pipeline/Backend/SpirvCrossDriver.cs:145-145]() to register this mapping with the `spirv-cross` compiler.

```mermaid
graph TD
    A[SpirvCrossDriver.Emit] --> B{Is HLSL?};
    B -- Yes --> C[Loop through plan.VertexAttributes];
    C --> D[For each VertexAttributeSemantic attribute];
    D --> E[Convert attribute.Semantic to byte* name];
    E --> F[Create HlslVertexAttributeRemap {Location, Semantic = name}];
    F --> G[Api.CompilerHlslAddVertexAttributeRemap(compiler, &entry, 1)];
    G --> C;
    C -- End Loop --> H[Continue Compilation];
    B -- No --> H;
```
**Diagram: Vertex Attribute Remapping for HLSL**
Sources: [Pipeline/Backend/SpirvCrossDriver.cs:75-78](), [Pipeline/Backend/SpirvCrossDriver.cs:137-149]()

## Authored Member Restoration

A significant challenge with `spirv-cross`'s HLSL backend is its tendency to flatten constant buffer members into a `<variable>_<member>` naming scheme, which can break Unity's property binding. The `RestoreAuthoredMembers` method [Pipeline/Backend/SpirvCrossDriver.cs:174-266]() addresses this by replacing these flattened identifiers with their original authored names.

The process involves:
1.  Iterating through `FlattenedBlock`s in the `EmissionPlan` [Pipeline/Backend/SpirvCrossDriver.cs:174-179]().
2.  For each block, it retrieves the `spirv-cross` generated name for the block variable using `Api.CompilerGetUndecoratedStructMemberName` [Pipeline/Backend/SpirvCrossDriver.cs:200-200]().
3.  It then iterates through each `AuthoredMember` within the block [Pipeline/Backend/SpirvCrossDriver.cs:203-203]().
4.  For each member, it constructs the expected `spirv-cross` flattened identifier by joining the variable name and the member name with an underscore, collapsing multiple underscores [Pipeline/Backend/SpirvCrossDriver.cs:206-210]().
5.  It performs a token-based replacement in the generated HLSL source code, replacing the `spirv-cross` flattened identifier with the `AuthoredMember.Name` [Pipeline/Backend/SpirvCrossDriver.cs:212-240]().
6.  A critical aspect is the validation: if a planned member's joined identifier is not found in the generated text, it indicates that Unity would not be able to bind that property. In such cases, the method returns an error message, preventing the generation of a potentially broken shader [Pipeline/Backend/SpirvCrossDriver.cs:242-247](). This ensures that any naming path issues are caught early.

```mermaid
graph TD
    A[SpirvCrossDriver.Emit] --> B{Is HLSL?};
    B -- Yes --> C[RestoreAuthoredMembers(compiler, ref text, plan.FlattenedBlocks)];
    C --> D{Loop through FlattenedBlock blocks};
    D --> E[Get spirv-cross variable name for block];
    E --> F{Loop through AuthoredMember members in block};
    F --> G[Construct expected spirv-cross flattened identifier: var_name_member_name];
    G --> H[Search and Replace flattened identifier with AuthoredMember.Name in text];
    H -- Not Found --> I[Return Error: Member not found in output];
    H -- Found --> F;
    F -- End Loop --> D;
    D -- End Loop --> J[Return null (success) or error string];
    B -- No --> K[Skip RestoreAuthoredMembers];
```
**Diagram: Authored Member Restoration Workflow**
Sources: [Pipeline/Backend/SpirvCrossDriver.cs:174-266]()

---

