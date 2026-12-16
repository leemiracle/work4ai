<!-- source: DeepWiki mcp.deepwiki.com · repo google/filament · page 4 Material System · fetched 2026-11-12 -->

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- android/filamat-android/src/main/cpp/MaterialBuilder.cpp
- android/filamat-android/src/main/java/com/google/android/filament/filamat/MaterialBuilder.java
- android/filament-android/src/main/cpp/Engine.cpp
- android/filament-android/src/main/java/com/google/android/filament/Engine.java
- docs/Filament.html
- docs/Filament.md.html
- docs/Materials.html
- docs/Materials.md.html
- filament/include/filament/Engine.h
- filament/src/Engine.cpp
- filament/src/Material.cpp
- filament/src/MaterialParser.cpp
- filament/src/MaterialParser.h
- filament/src/details/Engine.cpp
- filament/src/details/Engine.h
- filament/src/details/Material.cpp
- filament/src/details/Material.h
- libs/filabridge/include/filament/MaterialChunkType.h
- libs/filabridge/include/filament/MaterialEnums.h
- libs/filamat/include/filamat/MaterialBuilder.h
- libs/filamat/src/Enums.cpp
- libs/filamat/src/MaterialBuilder.cpp
- libs/filamat/src/shaders/CodeGenerator.cpp
- libs/filamat/src/shaders/CodeGenerator.h
- libs/filamat/src/shaders/MaterialInfo.h
- libs/filamat/src/shaders/ShaderGenerator.cpp
- libs/filamat/src/shaders/ShaderGenerator.h
- libs/filamat/tests/test_filamat.cpp
- shaders/CMakeLists.txt
- shaders/src/post_process_main.fs

</details>



The Material System is responsible for defining, compiling, and managing the visual appearance of surfaces in Filament. It provides a builder API for creating materials, a shader generation pipeline that produces optimized shaders for multiple graphics backends, and a variant system that enables runtime shader permutations based on rendering features.

For information about the shader compilation pipeline and cross-compilation to different backends, see [Shader Compilation Pipeline](#4.2). For details on runtime material loading and instance management, see [Runtime Material Management](#4.3). For the underlying graphics backend abstraction, see [Backend Architecture and Driver Interface](#5.1).

## System Overview

The material system consists of three major phases: material definition, shader generation and compilation, and runtime usage. Materials can be defined using either the `MaterialBuilder` C++ API or `.mat` files processed by the `matc` tool. Both paths converge on shader generation, which produces GLSL code that is then compiled to SPIR-V and cross-compiled to target-specific shader languages (MSL, WGSL, optimized GLSL). The output is a material package (`.filamat` file) containing all shader variants and metadata for runtime loading.

```mermaid
graph TB
    subgraph "Material Definition"
        MatFile[".mat File"]
        MatBuilder["MaterialBuilder C++ API<br/>(filamat/MaterialBuilder.h)"]
    end
    
    subgraph "Material Configuration"
        Props["Material Properties<br/>(baseColor, roughness, etc.)"]
        Params["User Parameters<br/>(uniforms, samplers)"]
        ShaderCode["Shader Code<br/>(material(), materialVertex())"]
        Settings["Rendering Settings<br/>(blending, culling, etc.)"]
    end
    
    subgraph "Shader Generation"
        ShaderGen["ShaderGenerator<br/>(ShaderGenerator.cpp)"]
        CodeGen["CodeGenerator<br/>(CodeGenerator.cpp)"]
        Variants["Variant Generation<br/>(lighting, shadows, skinning, etc.)"]
    end
    
    subgraph "Compilation Pipeline"
        GLSLOut["Generated GLSL"]
        GLSLang["GLSLang<br/>(GLSL → SPIR-V)"]
        SPIRVTools["SPIRV-Tools<br/>(Optimization)"]
        SPIRVCross["SPIRV-Cross<br/>(→ MSL, WGSL)"]
    end
    
    subgraph "Output"
        Package["Material Package<br/>(.filamat)"]
        ShaderBlob["Shader Binaries<br/>(SPIR-V, MSL, WGSL, GLSL)"]
        Metadata["Material Metadata<br/>(SIB, UIB, properties)"]
    end
    
    MatFile -->|"matc"| MatBuilder
    MatBuilder --> Props
    MatBuilder --> Params
    MatBuilder --> ShaderCode
    MatBuilder --> Settings
    
    Props --> ShaderGen
    Params --> ShaderGen
    ShaderCode --> ShaderGen
    Settings --> ShaderGen
    
    ShaderGen --> CodeGen
    ShaderGen --> Variants
    CodeGen --> GLSLOut
    Variants --> GLSLOut
    
    GLSLOut --> GLSLang
    GLSLang --> SPIRVTools
    SPIRVTools --> SPIRVCross
    
    SPIRVCross --> ShaderBlob
    GLSLOut --> ShaderBlob
    ShaderBlob --> Package
    Props --> Metadata
    Params --> Metadata
    Metadata --> Package
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:1-300](), [libs/filamat/src/shaders/ShaderGenerator.cpp:1-100](), [libs/filamat/src/shaders/CodeGenerator.cpp:1-100]()

## Material Definition Architecture

The `MaterialBuilder` class serves as the primary interface for defining materials. It collects material properties (which control the shading model and surface appearance), user-defined parameters (uniforms and samplers accessible in shader code), custom shader code, and raster state configuration. The builder pattern allows incremental configuration before compilation.

```mermaid
graph TB
    subgraph "MaterialBuilder Configuration"
        MB["MaterialBuilder"]
        
        ShadingModel["shading()<br/>LIT, UNLIT, SUBSURFACE, CLOTH"]
        MatDomain["materialDomain()<br/>SURFACE, POST_PROCESS, COMPUTE"]
        
        Props["Properties<br/>baseColor, roughness, metallic<br/>normal, emissive, etc."]
        Params["parameter()<br/>Uniforms & Samplers"]
        Constants["constant()<br/>Specialization Constants"]
        Buffers["buffer()<br/>SSBOs"]
        
        FragCode["material()<br/>Fragment shader code"]
        VertCode["materialVertex()<br/>Vertex shader code"]
        
        RasterState["Raster State<br/>blending(), culling()<br/>depthWrite(), etc."]
        
        Attributes["require()<br/>Required vertex attributes"]
        Variables["variable()<br/>Custom varyings"]
    end
    
    MB --> ShadingModel
    MB --> MatDomain
    MB --> Props
    MB --> Params
    MB --> Constants
    MB --> Buffers
    MB --> FragCode
    MB --> VertCode
    MB --> RasterState
    MB --> Attributes
    MB --> Variables
    
    subgraph "Internal Structures"
        PropList["PropertyList<br/>[MATERIAL_PROPERTIES_COUNT]"]
        ParamList["std::vector<Parameter>"]
        ConstList["ConstantList"]
        BufferList["BufferContainer"]
        MaterialCode["CString mMaterialFragmentCode"]
        VertexCode["CString mMaterialVertexCode"]
    end
    
    Props --> PropList
    Params --> ParamList
    Constants --> ConstList
    Buffers --> BufferList
    FragCode --> MaterialCode
    VertCode --> VertexCode
```

**Sources:** [libs/filamat/include/filamat/MaterialBuilder.h:217-640](), [libs/filamat/src/MaterialBuilder.cpp:203-760]()

### Material Properties vs Parameters

Filament distinguishes between **properties** and **parameters**:

| Concept | Purpose | Definition | Examples |
|---------|---------|------------|----------|
| **Properties** | Define which built-in material features are used | Static boolean flags checked during shader generation | `baseColor`, `roughness`, `metallic`, `normal`, `emissive` |
| **Parameters** | User-defined values passed to shaders | Runtime uniforms and samplers with types and names | `albedoMap` (sampler2D), `tint` (float4), `uvScale` (float2) |
| **Constants** | Compile-time specialization values | Integer, float, or boolean values with defaults | Feature toggles, configuration values |

Properties are defined in the `Property` enum and determine shader code generation. When a property is set (e.g., by calling `prepareMaterial(material)` and assigning `material.baseColor` in the fragment shader), the corresponding shader paths are included. Parameters are user-defined and declare additional uniforms or samplers that the material shader code can access.

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:206-240](), [libs/filamat/src/MaterialBuilder.cpp:283-361]()

## Shader Generation System

The `ShaderGenerator` class orchestrates shader code generation by combining material configuration with Filament's built-in shader libraries. It generates vertex, fragment, or compute shaders based on the material domain, injects user shader code at appropriate points, and produces variants for different rendering features.

```mermaid
graph TB
    subgraph "ShaderGenerator Inputs"
        Props["PropertyList<br/>(which properties are set)"]
        Vars["VariableList<br/>(custom varyings)"]
        Outputs["OutputList<br/>(custom outputs)"]
        UserFrag["User Fragment Code<br/>(material function)"]
        UserVert["User Vertex Code<br/>(materialVertex function)"]
        Defines["Preprocessor Defines"]
        Consts["Specialization Constants"]
        PushConsts["Push Constants"]
    end
    
    subgraph "CodeGenerator"
        CG["CodeGenerator<br/>(per shader model/API)"]
        Prolog["generateCommonProlog()<br/>(version, extensions, precision)"]
        Getters["generateSurfaceGetters()<br/>(material property accessors)"]
        Samplers["generateCommonSamplers()<br/>(SamplerInterfaceBlock)"]
        Uniforms["generateUniforms()<br/>(BufferInterfaceBlock)"]
        Varyings["generateSurfaceShaderInputs()<br/>(attributes, varyings)"]
    end
    
    subgraph "Built-in Shader Modules"
        Types["surface_types.glsl"]
        Common["common_*.glsl"]
        Lighting["surface_lighting.fs"]
        Shading["surface_shading_*.fs"]
        MainVS["surface_main.vs"]
        MainFS["surface_main.fs"]
    end
    
    subgraph "Variant System"
        VariantGen["generateSurfaceMaterialVariantDefines()"]
        FeatureFlags["Feature Flags<br/>(DIRECTIONAL_LIGHTING, SHADOWING,<br/>SKINNING, FOG, SSR, etc.)"]
        Combination["Multiple shader permutations<br/>per material"]
    end
    
    Props --> CG
    Vars --> CG
    UserFrag --> CG
    UserVert --> CG
    
    CG --> Prolog
    CG --> Getters
    CG --> Samplers
    CG --> Uniforms
    CG --> Varyings
    
    Prolog --> OutputShader["Generated GLSL Shader"]
    Types --> OutputShader
    Common --> OutputShader
    Getters --> OutputShader
    Samplers --> OutputShader
    Uniforms --> OutputShader
    Varyings --> OutputShader
    UserFrag --> OutputShader
    UserVert --> OutputShader
    Lighting --> OutputShader
    Shading --> OutputShader
    MainVS --> OutputShader
    MainFS --> OutputShader
    
    VariantGen --> FeatureFlags
    FeatureFlags --> Combination
    Combination --> OutputShader
```

**Sources:** [libs/filamat/src/shaders/ShaderGenerator.cpp:45-310](), [libs/filamat/src/shaders/CodeGenerator.cpp:40-450]()

### Shader Code Assembly

The `CodeGenerator` class handles the low-level details of assembling GLSL code. It generates platform-specific prologues (version directives, extensions, precision qualifiers), defines based on target API and shader model, and uniform/sampler declarations. The generated shader follows this structure:

1. **Prolog**: Version, extensions, target defines, precision qualifiers [libs/filamat/src/shaders/CodeGenerator.cpp:45-120]()
2. **Specialization Constants**: Reserved and user-defined constants
3. **Defines**: Material properties, variant features, platform capabilities [libs/filamat/src/shaders/ShaderGenerator.cpp:50-140]()
4. **Uniform Interface Blocks**: Material parameters (UIB), per-view data, per-renderable data
5. **Sampler Interface Block**: Material samplers with bindings [libs/filamat/src/shaders/CodeGenerator.cpp:615-786]()
6. **Built-in shader code**: Filament's common functions, lighting, shading models
7. **User shader code**: `material()` and `materialVertex()` functions
8. **Main function**: Entry point that calls user code and built-in systems

The `CodeGenerator` constructor takes shader model, target API, target language, and feature level as parameters, which control code generation decisions throughout the process [libs/filamat/src/shaders/CodeGenerator.h:58-100]().

**Sources:** [libs/filamat/src/shaders/CodeGenerator.cpp:45-391](), [libs/filamat/src/shaders/CodeGenerator.h:58-250]()

## Material Variants

Filament generates multiple shader variants per material to optimize for different rendering scenarios. Each variant is identified by a `Variant` bitfield that encodes which optional features are enabled. This avoids shader branching overhead by compiling separate shaders for each feature combination.

| Variant Flag | Purpose | When Enabled |
|--------------|---------|--------------|
| `DIRECTIONAL_LIGHTING` | Directional light evaluation | Scene has directional lights |
| `DYNAMIC_LIGHTING` | Point/spot light evaluation | Scene has dynamic lights |
| `SHADOW_RECEIVER` | Shadow mapping | Object receives shadows |
| `SKINNING_OR_MORPHING` | Skeletal animation / morphing | Renderable uses skinning or morph targets |
| `FOG` | Fog calculations | Fog is enabled in view |
| `VSM` | Variance shadow maps | VSM shadow mode is active |
| `SSR` | Screen-space reflections | SSR is enabled and material supports it |
| `STEREO` | Stereo rendering | Stereoscopic rendering is active |

The `UserVariantFilterMask` allows materials to filter out unused variants during compilation, reducing package size. For example, an unlit material can filter out all lighting-related variants.

```mermaid
graph LR
    subgraph "Variant Generation Process"
        Material["Material Definition"]
        Filter["UserVariantFilterMask<br/>(optional filtering)"]
        VariantList["Generate all valid<br/>variant combinations"]
        
        Material --> Filter
        Filter --> VariantList
    end
    
    subgraph "Per-Variant Compilation"
        V0["Variant 0x00<br/>(base, no features)"]
        V1["Variant 0x01<br/>(+directional lighting)"]
        V2["Variant 0x03<br/>(+directional +dynamic)"]
        Vn["Variant 0x...<br/>(other combinations)"]
        
        VariantList --> V0
        VariantList --> V1
        VariantList --> V2
        VariantList --> Vn
    end
    
    subgraph "Shader Output"
        V0 --> VS0["vertex shader"]
        V0 --> FS0["fragment shader"]
        V1 --> VS1["vertex shader"]
        V1 --> FS1["fragment shader"]
        V2 --> VS2["vertex shader"]
        V2 --> FS2["fragment shader"]
        Vn --> VSn["vertex shader"]
        Vn --> FSn["fragment shader"]
    end
    
    VS0 --> Package["Material Package<br/>All variants for all APIs"]
    FS0 --> Package
    VS1 --> Package
    FS1 --> Package
    VS2 --> Package
    FS2 --> Package
    VSn --> Package
    FSn --> Package
```

**Sources:** [libs/filamat/src/shaders/ShaderGenerator.cpp:50-87](), [libs/filabridge/include/filament/MaterialEnums.h:242-254](), [private/filament/Variant.h]()

## Material Shading Models

Filament supports multiple physically-based shading models, selected via the `shading()` method. The shading model determines which material properties are available and how lighting is calculated:

| Shading Model | Description | Key Properties |
|---------------|-------------|----------------|
| `UNLIT` | No lighting calculations | `baseColor`, `emissive` |
| `LIT` | Standard PBR (default) | `baseColor`, `roughness`, `metallic`, `reflectance`, `normal` |
| `SUBSURFACE` | Subsurface scattering | LIT properties + `subsurfaceColor`, `thickness` |
| `CLOTH` | Fabric materials | LIT properties + `sheenColor`, `subsurfaceColor` |
| `SPECULAR_GLOSSINESS` | Legacy model | `specularColor`, `glossiness` (instead of metallic/roughness) |

Each shading model generates different shader code via the corresponding `surface_shading_model_*.fs` file. The `Shading` enum value is passed to `ShaderGenerator`, which includes the appropriate shading implementation [libs/filabridge/include/filament/MaterialEnums.h:45-51]().

**Sources:** [libs/filabridge/include/filament/MaterialEnums.h:36-42](), [libs/filamat/src/MaterialBuilder.cpp:244-247](), [docs/Materials.md.html:56-289]()

## Material Packages

The output of material compilation is a `Package` object containing a binary blob in the `.filamat` format. This package includes:

- **Material metadata**: Name, shading model, blending mode, culling mode, and other raster state [libs/filamat/src/eiff/MaterialBinaryChunk.h]()
- **Interface blocks**: `SamplerInterfaceBlock` (SIB) for samplers, `BufferInterfaceBlock` (UIB) for uniforms
- **Shader binaries**: Compiled shaders for all variants and all target APIs (SPIR-V, MSL, WGSL, GLSL)
- **Shader dictionaries**: Compressed and deduplicated shader code [libs/filamat/src/eiff/BlobDictionary.h]()
- **Feature requirements**: Required vertex attributes, feature level, capabilities

The package format uses a chunked container structure (EIFF format) that allows efficient loading and querying without deserializing the entire blob [libs/filamat/src/eiff/ChunkContainer.h]().

```mermaid
graph TB
    subgraph "Material Package Structure (.filamat)"
        Header["Package Header<br/>(version, type)"]
        
        BinaryChunk["MaterialBinaryChunk<br/>(metadata, raster state)"]
        
        UIBChunk["MaterialInterfaceBlockChunk<br/>(UIB definition)"]
        SIBChunk["SamplerInterfaceBlock<br/>(SIB definition)"]
        
        DictText["DictionaryTextChunk<br/>(GLSL shaders, compressed)"]
        DictSpirv["DictionarySpirvChunk<br/>(SPIR-V shaders, compressed)"]
        
        MetalChunk["Metal shaders<br/>(MSL text)"]
        WgslChunk["WebGPU shaders<br/>(WGSL text)"]
    end
    
    Header --> BinaryChunk
    Header --> UIBChunk
    Header --> SIBChunk
    Header --> DictText
    Header --> DictSpirv
    Header --> MetalChunk
    Header --> WgslChunk
    
    subgraph "Runtime Loading"
        Package["Package::getData()"]
        Engine["Engine::createMaterial()"]
        FMaterial["FMaterial<br/>(internal material object)"]
    end
    
    BinaryChunk --> Package
    UIBChunk --> Package
    SIBChunk --> Package
    DictText --> Package
    DictSpirv --> Package
    MetalChunk --> Package
    WgslChunk --> Package
    
    Package --> Engine
    Engine --> FMaterial
```

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:891-1100](), [libs/filamat/src/eiff/ChunkContainer.h](), [libs/filamat/src/eiff/MaterialBinaryChunk.h]()

## Target APIs and Feature Levels

Materials are compiled for multiple target APIs and feature levels. The `targetApi()` method specifies which graphics APIs to support, and `platform()` selects mobile vs desktop shader models [libs/filamat/src/MaterialBuilder.cpp:122-130](). The `featureLevel()` method sets the minimum feature level, which determines available shader features:

| Feature Level | Description | Shader Version |
|---------------|-------------|----------------|
| `FEATURE_LEVEL_0` | OpenGL ES 2.0 | ESSL 100 |
| `FEATURE_LEVEL_1` | OpenGL ES 3.0 | ESSL 300 / GLSL 410 |
| `FEATURE_LEVEL_2` | OpenGL ES 3.1+ / Vulkan | ESSL 310 / GLSL 450 |

The `CodeGenerator` generates different GLSL based on these settings [libs/filamat/src/shaders/CodeGenerator.cpp:45-120](). Higher feature levels enable features like uniform buffer objects, instancing, and more texture formats.

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:116-201](), [libs/filamat/src/shaders/CodeGenerator.cpp:45-120]()

## Material Parameters and Uniforms

Material parameters declared via `parameter()` become uniforms or samplers in the generated shaders. They are collected into the `MaterialParams` uniform buffer and sampler block:

```mermaid
graph TB
    subgraph "Parameter Declaration"
        ParamUniform["parameter(name, UniformType)<br/>e.g., float, vec3, mat4"]
        ParamSampler["parameter(name, SamplerType)<br/>e.g., sampler2D, samplerCube"]
        ParamArray["parameter(name, size, UniformType)<br/>Uniform arrays"]
        ParamSubpass["subpass(name, SubpassType)<br/>Input attachments"]
        ParamBuffer["buffer(BufferInterfaceBlock)<br/>SSBOs"]
    end
    
    subgraph "Interface Block Generation"
        UIBBuilder["BufferInterfaceBlock::Builder<br/>ibb.add(...)"]
        SIBBuilder["SamplerInterfaceBlock::Builder<br/>sbb.add(...)"]
        
        ParamUniform --> UIBBuilder
        ParamArray --> UIBBuilder
        ParamSampler --> SIBBuilder
        
        UIBBuilder --> UIB["BufferInterfaceBlock<br/>name: 'MaterialParams'"]
        SIBBuilder --> SIB["SamplerInterfaceBlock<br/>name: 'MaterialParams'"]
    end
    
    subgraph "Shader Code Generation"
        UIB --> UniformBlock["layout(binding=0) uniform MaterialParams {<br/>  float paramName;<br/>  vec3 paramArray[N];<br/>} materialParams;"]
        
        SIB --> SamplerDecls["layout(binding=1) uniform sampler2D samplerName;<br/>layout(binding=2) uniform samplerCube cubeMap;"]
    end
    
    ParamSubpass --> SubpassInfo["SubpassInfo<br/>(input_attachment)"]
    ParamBuffer --> SSBOList["BufferContainer<br/>(user SSBOs)"]
```

In the generated shader code, parameters are accessible via the `materialParams` uniform block or directly by name for samplers. The `CodeGenerator::generateUniforms()` and `generateCommonSamplers()` methods handle code generation for these interface blocks [libs/filamat/src/shaders/CodeGenerator.cpp:615-786]().

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:283-385](), [libs/filamat/src/MaterialBuilder.cpp:638-711](), [libs/filamat/src/shaders/CodeGenerator.cpp:615-786]()

## Build Process

The material build process is initiated by calling `MaterialBuilder::build()`, which performs semantic analysis, generates shaders for all variants and targets, compiles them through the shader processing pipeline, and packages everything into a binary blob:

1. **Preparation**: Call `prepare()` to construct permutations and validate configuration [libs/filamat/src/MaterialBuilder.cpp:117-120]().
2. **Semantic Analysis**: Parse and validate user shader code using GLSLTools.
3. **Shader Generation**: For each target API, shader model, and variant, generate GLSL via `ShaderGenerator` [libs/filamat/src/shaders/ShaderGenerator.cpp:45-150]().
4. **Optimization**: Run shaders through GLSLPostProcessor (glslang → SPIRV-Tools → SPIRV-Cross).
5. **Packaging**: Compress and pack all shaders and metadata into a `Package` [libs/filamat/src/MaterialBuilder.cpp:891-1100]().

The build process uses a job system for parallel compilation of variants [libs/filamat/src/MaterialBuilder.cpp:59-62](). Each variant compilation is an independent job that can run concurrently.

**Sources:** [libs/filamat/src/MaterialBuilder.cpp:638-839](), [libs/filamat/src/MaterialBuilder.cpp:891-1100]()

---

