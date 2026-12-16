<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 5 Shader System · fetched 2026-11-12 -->

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- WickedEngine/offlineshadercompiler.cpp
- WickedEngine/shaders/ShaderInterop_Renderer.h
- WickedEngine/shaders/Shaders_SOURCE.vcxitems
- WickedEngine/shaders/Shaders_SOURCE.vcxitems.filters
- WickedEngine/shaders/globals.hlsli
- WickedEngine/shaders/lightingHF.hlsli
- WickedEngine/shaders/objectHF.hlsli
- WickedEngine/shaders/shadingHF.hlsli
- WickedEngine/shaders/shadowHF.hlsli
- WickedEngine/shaders/surfaceHF.hlsli
- WickedEngine/wiEnums.h
- WickedEngine/wiRenderer.cpp
- WickedEngine/wiRenderer.h
- WickedEngine/wiVersion.cpp

</details>



The Wicked Engine shader system is responsible for compiling, loading, and managing shaders used throughout the rendering pipeline. It provides a framework for shader permutations, runtime shader compilation, and efficient shader resource binding through a unified interface.

This page covers the core shader management infrastructure, including shader compilation, loading, and the shader interoperability layer. For information about specific rendering techniques, see [Core Rendering Architecture](#2).

## Overview

The shader system in Wicked Engine consists of several key components:

1. **Shader Compilation** - Handles offline and runtime compilation of HLSL shaders
2. **Shader Loading** - Manages loading of precompiled shader binaries
3. **Shader Interoperability** - Provides shared structures between C++ and HLSL
4. **Shader Resource Binding** - Manages descriptor tables and root signatures

```mermaid
flowchart TD
    subgraph "Shader System"
        ShaderCompiler["Shader Compiler"]
        ShaderLoader["Shader Loader"]
        ShaderInterop["Shader Interop Headers"]
        ShaderRegistry["Shader Registry"]
        
        ShaderCompiler --> ShaderLoader
        ShaderInterop --> ShaderCompiler
        ShaderLoader --> ShaderRegistry
    end
    
    subgraph "Renderer"
        RenderPipelines["Render Pipelines"]
        MaterialSystem["Material System"]
        
        RenderPipelines --> ShaderRegistry
        MaterialSystem --> ShaderRegistry
    end
    
    subgraph "Graphics API"
        GraphicsDevice["Graphics Device"]
        
        ShaderRegistry --> GraphicsDevice
    end
```

Sources: [WickedEngine/wiRenderer.cpp:725-832](), [WickedEngine/wiRenderer.h:94-107]()

## Shader Compilation

Wicked Engine supports both offline and runtime shader compilation. The shader compiler is responsible for converting HLSL shader code into bytecode that can be executed by the GPU.

### Offline Compilation

The engine includes an offline shader compiler tool (`offlineshadercompiler.cpp`) that can precompile all shaders in the engine. This is useful for:

1. Reducing load times by avoiding runtime compilation
2. Validating all shaders compile correctly during development
3. Creating shader dumps for platforms where runtime compilation is not available

```mermaid
flowchart LR
    HLSL["HLSL Source Files"] --> OfflineCompiler["Offline Shader Compiler"]
    OfflineCompiler --> CompiledShaders["Compiled Shader Binaries"]
    OfflineCompiler --> ShaderDump["Shader Dump (wiShaderDump.h)"]
    
    CompiledShaders --> Runtime["Runtime Shader Loading"]
    ShaderDump --> Runtime
```

Sources: [WickedEngine/offlineshadercompiler.cpp:1-85]()

### Runtime Compilation

The engine can also compile shaders at runtime if needed. This is particularly useful during development when shaders are frequently modified. The runtime compilation process:

1. Checks if a shader binary is outdated or missing
2. Compiles the HLSL source code using the appropriate shader model
3. Saves the compiled binary for future use
4. Loads the compiled shader into the graphics device

```cpp
bool LoadShader(
    ShaderStage stage,
    Shader& shader,
    const std::string& filename,
    ShaderModel minshadermodel = ShaderModel::SM_6_0,
    const wi::vector<std::string>& permutation_defines = {}
)
```

Sources: [WickedEngine/wiRenderer.cpp:733-832]()

## Shader Loading and Management

The shader system maintains a registry of all shaders used by the engine. Shaders are identified by an enumeration (`SHADERTYPE`) that maps to specific shader instances.

### Shader Registry

The shader registry is a collection of arrays that store different types of shader resources:

```cpp
Shader shaders[SHADERTYPE_COUNT];
Texture textures[TEXTYPE_COUNT];
InputLayout inputLayouts[ILTYPE_COUNT];
RasterizerState rasterizers[RSTYPES_COUNT];
DepthStencilState depthStencils[DSSTYPES_COUNT];
BlendState blendStates[BSTYPES_COUNT];
GPUBuffer buffers[BUFFERTYPES_COUNT];
Sampler samplers[SAMPLER_COUNT];
```

Sources: [WickedEngine/wiRenderer.cpp:51-58]()

### Shader Loading Process

The shader loading process follows these steps:

1. Check if a precompiled shader binary exists in the shader dump
2. If not, check if a compiled shader binary exists on disk
3. If the shader is outdated or missing, compile it from source
4. Load the shader binary into the graphics device

```mermaid
flowchart TD
    Start["Load Shader Request"] --> CheckDump{"Check Shader Dump"}
    CheckDump -->|"Found"| LoadFromDump["Load from Shader Dump"]
    CheckDump -->|"Not Found"| CheckFile{"Check File System"}
    
    CheckFile -->|"Found"| CheckOutdated{"Is Outdated?"}
    CheckFile -->|"Not Found"| Compile["Compile from Source"]
    
    CheckOutdated -->|"Yes"| Compile
    CheckOutdated -->|"No"| LoadFromFile["Load from File"]
    
    Compile --> SaveToDisk["Save to Disk"]
    SaveToDisk --> LoadFromFile
    
    LoadFromDump --> CreateShader["Create Shader in Device"]
    LoadFromFile --> CreateShader
    
    CreateShader --> End["Return Shader"]
```

Sources: [WickedEngine/wiRenderer.cpp:733-832](), [WickedEngine/wiRenderer.h:94-107]()

## Shader Permutations

Wicked Engine supports shader permutations to handle different rendering scenarios without duplicating code. Permutations are created by defining different preprocessor macros for the same shader source.

### Permutation System

The permutation system works by:

1. Appending permutation-specific defines to the shader filename
2. Compiling each permutation as a separate shader
3. Selecting the appropriate permutation at runtime based on rendering conditions

```cpp
bool LoadShader(
    ShaderStage stage,
    Shader& shader,
    const std::string& filename,
    ShaderModel minshadermodel,
    const wi::vector<std::string>& permutation_defines
)
{
    std::string shaderbinaryfilename = SHADERPATH + filename;

    if (!permutation_defines.empty())
    {
        std::string ext = wi::helper::GetExtensionFromFileName(shaderbinaryfilename);
        shaderbinaryfilename = wi::helper::RemoveExtension(shaderbinaryfilename);
        for (auto& def : permutation_defines)
        {
            shaderbinaryfilename += "_" + def;
        }
        shaderbinaryfilename += "." + ext;
    }
    
    // ... rest of loading logic
}
```

Sources: [WickedEngine/wiRenderer.cpp:733-752]()

### Object Shader Permutations

A good example of shader permutations is the object shader system, which uses different permutations based on:

- Render pass type (main, shadow, prepass, etc.)
- Material properties (alpha testing, transparency, etc.)
- Rendering features (tessellation, mesh shaders, etc.)

```mermaid
flowchart TD
    ObjectShader["Object Shader"] --> RenderPass{"Render Pass"}
    
    RenderPass -->|"Main"| MainPass["Main Pass Permutation"]
    RenderPass -->|"Shadow"| ShadowPass["Shadow Pass Permutation"]
    RenderPass -->|"Prepass"| PrepassPass["Prepass Permutation"]
    
    MainPass --> MaterialType{"Material Type"}
    
    MaterialType -->|"Opaque"| OpaqueShader["Opaque Shader"]
    MaterialType -->|"Transparent"| TransparentShader["Transparent Shader"]
    
    OpaqueShader --> Features{"Features"}
    
    Features -->|"Tessellation"| TessellationShader["Tessellation Shader"]
    Features -->|"Alpha Test"| AlphaTestShader["Alpha Test Shader"]
    Features -->|"Mesh Shader"| MeshShader["Mesh Shader"]
```

Sources: [WickedEngine/wiRenderer.cpp:408-662](), [WickedEngine/shaders/objectHF.hlsli:1-450]()

## Shader Interoperability Layer

The shader interoperability layer provides shared structures and constants between C++ and HLSL code. This ensures that data passed between the CPU and GPU is correctly interpreted by both sides.

### Interop Headers

The interop headers define structures that are shared between C++ and HLSL:

- `ShaderInterop.h` - Base interop definitions
- `ShaderInterop_Renderer.h` - Renderer-specific structures
- `ShaderInterop_Postprocess.h` - Post-processing structures
- `ShaderInterop_Raytracing.h` - Ray tracing structures
- `ShaderInterop_BVH.h` - BVH acceleration structures
- `ShaderInterop_DDGI.h` - Dynamic diffuse global illumination
- `ShaderInterop_VXGI.h` - Voxel-based global illumination
- `ShaderInterop_FSR2.h` - FidelityFX Super Resolution 2.0

These headers define structures like:

```cpp
struct ShaderMaterial
{
    uint2 baseColor;
    uint2 normalmap_pom_alphatest_displacement;
    uint2 roughness_reflectance_metalness_refraction;
    uint2 emissive_cloak;
    // ... more properties
    
    ShaderTextureSlot textures[TEXTURESLOT_COUNT];
    
    // ... methods
};
```

Sources: [WickedEngine/shaders/ShaderInterop_Renderer.h:163-414]()

### Constant Buffers

The interop layer also defines constant buffers that are used to pass per-frame, per-camera, and per-object data to shaders:

```cpp
struct FrameCB
{
    ShaderScene scene;
    ShaderCamera camera;
    ShaderCamera camera_previous;
    ShaderCamera camera_reflection;
    uint2 internal_resolution;
    float2 internal_resolution_rcp;
    // ... more properties
};
```

Sources: [WickedEngine/shaders/globals.hlsli:1-1000]()

## Shader Resource Binding

Wicked Engine uses a bindless rendering approach for shader resource binding. This allows shaders to access a large number of resources without rebinding them for each draw call.

### Root Signature

The engine defines a default root signature that is used by most shaders:

```cpp
#define WICKED_ENGINE_DEFAULT_ROOTSIGNATURE \
    "RootFlags(ALLOW_INPUT_ASSEMBLER_INPUT_LAYOUT), " \
    "RootConstants(num32BitConstants=12, b999), " \
    "CBV(b0), " \
    "CBV(b1), " \
    "CBV(b2), " \
    "DescriptorTable( " \
        "CBV(b3, numDescriptors = 11, flags = DATA_STATIC_WHILE_SET_AT_EXECUTE)," \
        "SRV(t0, numDescriptors = 16, flags = DESCRIPTORS_VOLATILE | DATA_STATIC_WHILE_SET_AT_EXECUTE)," \
        "UAV(u0, numDescriptors = 16, flags = DESCRIPTORS_VOLATILE | DATA_STATIC_WHILE_SET_AT_EXECUTE)" \
    ")," \
    // ... more descriptor tables
```

Sources: [WickedEngine/shaders/globals.hlsli:204-260]()

### Bindless Resources

The bindless approach uses descriptor tables with unbounded descriptors:

```cpp
// In HLSL:
Texture2D bindless_textures[] : register(t0, space2);
Texture2D<float4> bindless_textures_float4[] : register(t0, space3);
Texture2D<float2> bindless_textures_float2[] : register(t0, space4);
// ... more bindless resource arrays
```

This allows shaders to access resources using indices rather than explicit bindings:

```cpp
// In HLSL:
Texture2D<half4> tex = bindless_textures_half4[descriptor_index(material.textures[BASECOLORMAP].texture_descriptor)];
```

Sources: [WickedEngine/shaders/globals.hlsli:261-350]()

## Shader Compilation Pipeline

The shader compilation pipeline handles the process of converting HLSL source code to shader bytecode. This includes preprocessing, compilation, and optimization.

```mermaid
flowchart TD
    HLSLSource["HLSL Source Code"] --> Preprocessor["Preprocessor"]
    Preprocessor --> Compiler["HLSL Compiler"]
    Compiler --> Optimizer["Optimizer"]
    Optimizer --> ByteCode["Shader Bytecode"]
    
    Defines["Permutation Defines"] --> Preprocessor
    IncludeDirs["Include Directories"] --> Preprocessor
    ShaderModel["Shader Model"] --> Compiler
    OptimizationLevel["Optimization Level"] --> Optimizer
```

Sources: [WickedEngine/wiRenderer.cpp:780-804](), [WickedEngine/offlineshadercompiler.cpp:1-85]()

### Shader Compiler Input

The shader compiler takes several inputs:

```cpp
struct CompilerInput
{
    std::string shadersourcefilename;
    ShaderStage stage = ShaderStage::Count;
    ShaderModel minshadermodel = ShaderModel::SM_5_0;
    wi::vector<std::string> include_directories;
    wi::vector<std::string> defines;
    std::string format;
};
```

Sources: [WickedEngine/wiRenderer.cpp:780-788]()

### Shader Compiler Output

The compiler produces a binary output and metadata:

```cpp
struct CompilerOutput
{
    wi::vector<uint8_t> shaderdata;
    size_t shadersize = 0;
    std::string error_message;
    
    bool IsValid() const { return shadersize > 0; }
};
```

Sources: [WickedEngine/wiRenderer.cpp:791-804]()

## Shader Types and Enumerations

The engine defines various enumerations to identify different types of shaders and resources.

### Shader Stage Types

```cpp
enum SHADERTYPE
{
    // Vertex shaders
    VSTYPE_OBJECT_DEBUG,
    VSTYPE_OBJECT_COMMON,
    VSTYPE_OBJECT_SIMPLE,
    // ... more vertex shader types
    
    // Pixel shaders
    PSTYPE_OBJECT_PERMUTATION_BEGIN,
    PSTYPE_OBJECT_PERMUTATION_END = PSTYPE_OBJECT_PERMUTATION_BEGIN + SHADERTYPE_BIN_COUNT,
    // ... more pixel shader types
    
    // Compute shaders
    CSTYPE_LUMINANCE_PASS1,
    CSTYPE_LUMINANCE_PASS2,
    // ... more compute shader types
    
    // ... other shader stages
    
    SHADERTYPE_COUNT,
};
```

Sources: [WickedEngine/wiEnums.h:109-424]()

### Render Pass Types

```cpp
enum RENDERPASS
{
    RENDERPASS_MAIN,
    RENDERPASS_PREPASS,
    RENDERPASS_PREPASS_DEPTHONLY,
    RENDERPASS_ENVMAPCAPTURE,
    RENDERPASS_SHADOW,
    RENDERPASS_VOXELIZE,
    RENDERPASS_RAINBLOCKER,
    RENDERPASS_COUNT
};
```

Sources: [WickedEngine/wiEnums.h:48-58]()

## Shader System Integration with Renderer

The shader system is tightly integrated with the renderer. The renderer uses the shader system to:

1. Load and manage shaders
2. Create pipeline states
3. Bind shader resources
4. Update shader constants

```mermaid
flowchart TD
    Renderer["wi::renderer"] --> ShaderSystem["Shader System"]
    
    ShaderSystem --> ShaderRegistry["Shader Registry"]
    ShaderSystem --> ShaderLoader["Shader Loader"]
    ShaderSystem --> PipelineStateCache["Pipeline State Cache"]
    
    Renderer --> BindCommonResources["BindCommonResources()"]
    Renderer --> BindCameraCB["BindCameraCB()"]
    Renderer --> DrawScene["DrawScene()"]
    
    BindCommonResources --> ShaderRegistry
    BindCameraCB --> ShaderRegistry
    DrawScene --> PipelineStateCache
```

Sources: [WickedEngine/wiRenderer.cpp:242-355](), [WickedEngine/wiRenderer.h:242-355]()

## Shader System Usage

The shader system is used throughout the engine for various rendering tasks. Here are some examples of how the shader system is used:

### Loading Shaders

```cpp
// Load a vertex shader
LoadShader(ShaderStage::VS, shaders[VSTYPE_OBJECT_COMMON], "objectVS_common.cso");

// Load a pixel shader with permutation defines
LoadShader(ShaderStage::PS, shaders[PSTYPE_COPY_STENCIL_BIT_MSAA], "copyStencilBitPS.cso", ShaderModel::SM_6_0, {"MSAA"});
```

Sources: [WickedEngine/wiRenderer.cpp:845-957]()

### Creating Pipeline States

```cpp
// Get a pipeline state for an object with specific properties
ObjectRenderingVariant variant;
variant.bits.renderpass = RENDERPASS_MAIN;
variant.bits.shadertype = material.shaderType;
variant.bits.blendmode = material.GetBlendMode();
variant.bits.cullmode = material.GetCullMode();
variant.bits.tessellation = tessellation;
variant.bits.alphatest = material.IsAlphaTestEnabled();
variant.bits.sample_count = sample_count;
variant.bits.mesh_shader = mesh_shader;

PipelineState* pso = GetObjectPSO(variant);
```

Sources: [WickedEngine/wiRenderer.cpp:380-384]()

### Binding Shader Resources

```cpp
// Bind common resources used by all shaders
void BindCommonResources(wi::graphics::CommandList cmd)
{
    device->BindConstantBuffer(CB_GETBINDSLOT(FrameCB), buffers[BUFFERTYPE_FRAMECB], cmd);
    
    // ... bind other common resources
}
```

Sources: [WickedEngine/wiRenderer.cpp:242-355]()

## Conclusion

The Wicked Engine shader system provides a flexible and efficient framework for managing shaders in a modern rendering engine. Key features include:

1. Support for both offline and runtime shader compilation
2. A comprehensive shader permutation system
3. A robust shader interoperability layer
4. Efficient bindless resource binding
5. Integration with the renderer for seamless shader usage

This system allows the engine to support a wide range of rendering techniques while maintaining good performance and flexibility.

---

