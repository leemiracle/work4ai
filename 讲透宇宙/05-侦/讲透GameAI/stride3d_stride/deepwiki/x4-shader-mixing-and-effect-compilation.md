<!-- source: DeepWiki mcp.deepwiki.com · repo stride3d/stride · extra page Shader Mixing and Effect Compilation · fetched 2026-11-12 -->

# Shader Mixing and Effect Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sources/core/Stride.Core.Mathematics.Tests/TestToString.cs
- sources/engine/Stride.Graphics/Effects/Effect.cs
- sources/engine/Stride.Graphics/Properties/AssemblyInfo.cs
- sources/engine/Stride.Rendering/Rendering/Materials/Hair/MaterialHairShared.cs
- sources/shaders/Stride.Shaders.Compilers/Direct3D/ShaderCompiler.cs
- sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs
- sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs
- sources/shaders/Stride.Shaders.Compilers/Properties/AssemblyInfo.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Decorations.cs
- sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Reflection.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderSourceComparer.cs
- sources/shaders/Stride.Shaders.Compilers/ShaderSourceManager.cs
- sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs
- sources/shaders/Stride.Shaders.Compilers/native/spirv_to_dxil.VERSION.txt
- sources/shaders/Stride.Shaders.Compilers/native/spirv_to_dxil.dll
- sources/shaders/Stride.Shaders.Generators/EffectCodeWriter.cs
- sources/shaders/Stride.Shaders.Generators/EffectGenerator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.CBuffer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Analysis/StreamAnalyzer.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/LiveAnalysis.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Models/ResourceInfo.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Transformation/MethodDuplicator.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs
- sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/Validator.cs
- sources/shaders/Stride.Shaders.Tests/InitializerListTests.cs
- sources/shaders/Stride.Shaders.Tests/KeysGeneratorTests.cs
- sources/shaders/Stride.Shaders.Tests/Spv2DxilTests.cs
- sources/shaders/Stride.Shaders.Tests/TightStructuredBufferTests.cs
- sources/shaders/Stride.Shaders/ShaderSourceToCode.cs
- sources/shaders/assets/SDSL/CompilerTests/InitializerListErrors.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSBufferAsParameter.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSByteAddressBuffer.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSEarlyReturnUndefPhi.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSExecModeOverride.sdsl
- sources/shaders/assets/SDSL/ComputeTests/CSHalfTexture.sdsl
- sources/shaders/assets/SDSL/RenderTests/BraceInitializers.sdsl
- sources/shaders/assets/SDSL/RenderTests/BufferParameterTwoStages.sdsl
- sources/shaders/assets/SDSL/RenderTests/PixelShaderUav.sdsl
- sources/shaders/assets/SDSL/RenderTests/StageMethodControlFlow.sdsl
- sources/shaders/assets/SDSL/RenderTests/UsingNamespace.sdsl

</details>



This page details the technical pipeline that transforms high-level Stride Shader Language (SDSL) mixins into optimized GPU bytecode, covering inheritance and composition resolution in `ShaderMixer`, interface and stream processing via `InterfaceProcessor`, the `EffectCompiler` pipeline, translation from SPIR-V to DXIL and HLSL via `SpirvTranslator` and native shims, and multi-layered shader caching.

## Effect Compilation Pipeline

The compilation process is orchestrated by the `EffectCompiler` class. It manages the transition from a tree of `ShaderSource` objects (representing mixins and compositions) to a final `EffectBytecode`.

### High-Level Workflow
1. **Macro Initialization**: The compiler injects platform-specific macros (e.g., `STRIDE_GRAPHICS_API_VULKAN` or `STRIDE_GRAPHICS_API_DIRECT3D11`) and profile macros based on the target `GraphicsPlatform` and `GraphicsProfile` [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:125-155]().
2. **Shader Mixing**: The `ShaderMixer` is invoked to resolve the mixin inheritance hierarchy and merge multiple SPIR-V modules into a single logical unit [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:105-175]().
3. **Validation**: If enabled, the resulting SPIR-V bytecode is validated using `spirv-val` via the `SpirvTools` wrapper [sources/shaders/Stride.Shenders.Compilers/EffectCompiler.cs:54-58](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175]().
4. **Translation**: For non-Vulkan platforms, the SPIR-V is translated. For Direct3D 11, it is translated to HLSL via `SpirvTranslator` (utilizing SPIRV-Cross) [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:64-101]().

### Code Entity Space: EffectCompiler
| Entity | Role |
| :--- | :--- |
| `EffectCompiler` | Main entry point for compiling `ShaderMixinSource` into `EffectBytecode` [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:37](). |
| `ShaderMixer` | Resolves SDSL inheritance and performs SPIR-V module merging [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:18](). |
| `FileShaderLoader` | Handles loading `.sdsl` files from the virtual file system and manages source-level caching [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:89-103](). |
| `SpirvTranslator` | Bridge to `SPIRV-Cross` for generating HLSL/GLSL from SPIR-V [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:15-24](). |

Sources: [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:37-175](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175](), [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:15-101]()

## ShaderMixer and Mixin Resolution

The `ShaderMixer` is responsible for the mixing phase of SDSL. Unlike traditional text-concatenation shader systems, Stride merges shaders at the SPIR-V intermediate representation level.

### MergeSDSL Process
The mixing process combines inherited classes and composition trees:
1. **Inheritance and Composition Evaluation**: It evaluates `ShaderMixinSource` and `ShaderClassSource` to build a flat list of inherited classes and compositions [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:105-175]().
2. **Module Merging**: It iterates through mixin nodes, merging their instructions into a global `SpirvContext` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-50]().
3. **Interface Processing**: The `InterfaceProcessor` analyzes input/output attributes and generates entry point wrappers [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:24-155]().
4. **CBuffer Generation**: Any non-static variables are automatically moved into a `Globals` constant buffer if not explicitly assigned to one [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-47]().

### Mixin Resolution Architecture
Title: "SDSL Mixin Resolution Data Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        A["ShaderSourceSDSL"] --> B["MixinInheritanceResolution"]
        B --> C["CompositionResolution"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        B --> D["EvaluateInheritanceAndCompositions"]
        C --> E["ProcessClasses"]
        D --> F["ShaderMixinInstantiation"]
        E --> G["SpirvBuilder.GetOrLoadShader"]
        F --> H["SpirvContext"]
    end

    G --> H
    H --> I["MergedSpirvBuffer"]
```
Sources: [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:105-175](), [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-50](), [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.Reflection.cs:20-66]()

## Interface and Stream Processing

Once modules are merged, the `InterfaceProcessor` (`Stride.Shaders.Spirv.Processing.Interfaces.InterfaceProcessor`) processes entry points, stream variables, and compositions [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:24-155]().

### Key Steps in Interface Processing
1. **Composition Function Collection**: Identifies functions declared inside compositions, preventing them from being incorrectly picked as shader entry points [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:66-92]().
2. **Entry Point Resolution**: Resolves entry points like `VSMain`, `PSMain`, or `CSMain`, tracking override chains [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:96-134]().
3. **Stream Analysis and Merging**: `StreamAnalyzer` analyzes stream usage per stage, and `VariableMerger` merges variables carrying identical semantics [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:154-155]().
4. **Dead Code Elimination**: `DeadCodeRemover` strips unreferenced methods, resources, and unneeded constant buffer entries to ensure optimal binding layouts [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-154]().

Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/InterfaceProcessor.cs:24-155](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Processing/Interfaces/Cleanup/DeadCodeRemover.cs:40-154]()

## Constant Buffer Generation and Layout

When global variables are defined outside explicit constant buffers (`cbuffer`), `ShaderMixer` automatically generates a default constant buffer named `Globals` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-50]().

### CBuffer Generation Steps
1. **Member Collection**: Scans temporary instructions for `OpVariableSDSL` with `Uniform` storage class that are not part of an explicit block [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:29-43]().
2. **Constant Buffer Declaration**: Registers a new `ConstantBufferSymbol` with the collected members and assigns binding slots using `SpirvContext.DeclareCBuffer` [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:49-67]().
3. **Access Rewriting**: Replaces direct loads and stores of individual global variables with `OpAccessChain` instructions indexing into the new `Globals` constant buffer [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:73-118]().
4. **Buffer Alignment Rules**: Layout and padding are computed via `SpirvBuilder.TypeSizeInBuffer` supporting `AlignmentRules.CBuffer`, `AlignmentRules.StructuredBuffer`, and `AlignmentRules.StructuredBufferTight` [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.CBuffer.cs:25-68]().

Sources: [sources/shaders/Stride.Shaders.Compilers/SDSL/ShaderMixer.CBuffers.cs:20-135](), [sources/shaders/Stride.Shaders.Parsers/Spirv/Building/Builder.CBuffer.cs:25-68]()

## SPIR-V Validation and Translation

Stride uses SPIR-V as its common interchange format. Platform-specific backends consume or translate this bytecode.

### Translation and Validation Flow
Title: "Spirv Validation and Translation Pipeline"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        A["MergedSpirvBytecode"] --> B["SpirvValidation"]
        A --> C["TargetBackendSelection"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        B --> D["SpirvTools.Validate"]
        C --> E["SpirvTranslator.Translate"]
        E --> F["Backend.Hlsl (SpirvCross)"]
        E --> G["Direct3D 12 (Spv2DXIL)"]
    end

    D --> H["ValidationDiagnosticResult"]
    F --> I["HlslShaderSource"]
    G --> J["DxilBytecode"]
```
Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175](), [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:64-101](), [sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs:173-185]()

1. **Vulkan**: Consumes the generated SPIR-V bytecode directly without translation.
2. **Direct3D 11**: Uses `SpirvTranslator` to interface with `SPIRV-Cross`, configuring option flags such as `EmitLineDirectives` and `HlslShaderModel` (Model 50), and remapping user semantics [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:90-140]().
3. **Direct3D 12**: Leverages native translation pipelines via `Spv2DXIL.spirv_to_dxil` to convert SPIR-V directly into DXIL bytecode [sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs:173-185]().

Sources: [sources/shaders/Stride.Shaders.Parsers/Spirv/Tools/SpirvTools.cs:124-175](), [sources/shaders/Stride.Shaders.Compilers/SpirvTranslator.cs:64-140](), [sources/shaders/Stride.Shaders.Compilers/Direct3D/Spv2DXIL.cs:173-185]()

## Shader Caching

To avoid recompiling complex mixin graphs on every startup, Stride caches compiled shader artifacts.

- **Cache Invalidation**: The system tracks file dependencies and computes source hashes using `EffectCompiler.GetShaderSourceHash` and `ShaderSourceManager` lookups [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:75-78]().
- **Resetting Cache**: When source files are modified at runtime or in editor workflows, `EffectCompiler.ResetCache` deletes obsolete cache entries via `FileShaderLoader` [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:84-87]().

Sources: [sources/shaders/Stride.Shaders.Compilers/EffectCompiler.cs:75-87]()

---

