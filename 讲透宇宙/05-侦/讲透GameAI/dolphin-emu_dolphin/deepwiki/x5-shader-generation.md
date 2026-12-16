<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · extra page Shader Generation · fetched 2026-11-12 -->

# Shader Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp
- Source/Core/VideoBackends/OGL/ProgramShaderCache.h
- Source/Core/VideoBackends/Software/Clipper.cpp
- Source/Core/VideoBackends/Software/Clipper.h
- Source/Core/VideoBackends/Software/EfbCopy.h
- Source/Core/VideoBackends/Software/NativeVertexFormat.h
- Source/Core/VideoBackends/Software/Rasterizer.cpp
- Source/Core/VideoBackends/Software/Rasterizer.h
- Source/Core/VideoBackends/Software/SetupUnit.cpp
- Source/Core/VideoBackends/Software/SetupUnit.h
- Source/Core/VideoBackends/Software/Tev.cpp
- Source/Core/VideoBackends/Software/Tev.h
- Source/Core/VideoBackends/Software/TransformUnit.cpp
- Source/Core/VideoCommon/ConstantManager.h
- Source/Core/VideoCommon/FramebufferShaderGen.cpp
- Source/Core/VideoCommon/FramebufferShaderGen.h
- Source/Core/VideoCommon/GeometryShaderGen.cpp
- Source/Core/VideoCommon/GeometryShaderGen.h
- Source/Core/VideoCommon/IndexGenerator.cpp
- Source/Core/VideoCommon/IndexGenerator.h
- Source/Core/VideoCommon/LightingShaderGen.cpp
- Source/Core/VideoCommon/LightingShaderGen.h
- Source/Core/VideoCommon/PixelShaderGen.cpp
- Source/Core/VideoCommon/PixelShaderGen.h
- Source/Core/VideoCommon/PixelShaderManager.cpp
- Source/Core/VideoCommon/PixelShaderManager.h
- Source/Core/VideoCommon/ShaderGenCommon.cpp
- Source/Core/VideoCommon/ShaderGenCommon.h
- Source/Core/VideoCommon/Statistics.cpp
- Source/Core/VideoCommon/Statistics.h
- Source/Core/VideoCommon/TextureConversionShader.cpp
- Source/Core/VideoCommon/TextureConversionShader.h
- Source/Core/VideoCommon/TextureConverterShaderGen.cpp
- Source/Core/VideoCommon/TextureConverterShaderGen.h
- Source/Core/VideoCommon/UberShaderCommon.cpp
- Source/Core/VideoCommon/UberShaderCommon.h
- Source/Core/VideoCommon/UberShaderPixel.cpp
- Source/Core/VideoCommon/UberShaderPixel.h
- Source/Core/VideoCommon/UberShaderVertex.cpp
- Source/Core/VideoCommon/UberShaderVertex.h
- Source/Core/VideoCommon/VertexShaderGen.cpp
- Source/Core/VideoCommon/VertexShaderGen.h
- Source/Core/VideoCommon/VertexShaderManager.cpp
- Source/Core/VideoCommon/VertexShaderManager.h
- Source/Core/VideoCommon/XFMemory.h
- Source/Core/VideoCommon/XFStructs.cpp

</details>



The shader generation system dynamically creates GPU shaders to emulate the GameCube/Wii graphics processor's programmable pipeline. This system translates the console's GPU state into modern shader code (GLSL/HLSL/MSL) that can execute on the host graphics API. Shader generation produces vertex shaders, pixel/fragment shaders, and geometry shaders based on the current configuration of the emulated GPU's register state.

For information about shader caching and compilation, see [Shader Cache](#3.2.2). For the overall graphics pipeline architecture, see [Graphics System](#3).

## Overview

The GameCube and Wii use a fixed-function pipeline with programmable elements controlled through register state rather than explicit shader programs. Dolphin emulates this by generating shader source code dynamically based on GPU register configurations. Each unique combination of relevant GPU state produces a distinct shader variant, identified by a Unique ID (UID).

The system supports two shader generation approaches:

- **Specialized Shaders**: Generate one optimized shader per unique GPU state configuration.
- **Ubershaders**: Generate generic shaders with runtime branching that handle multiple states, primarily used to avoid "shader stutter" by providing a fallback while specialized shaders compile asynchronously.

## Shader UID System

### UID Structure

Each shader type uses a UID structure that captures all GPU state affecting that shader's behavior. The UID serves as both a cache key and a complete specification of the shader to generate.

```mermaid
graph TB
    subgraph "GPU State Sources"
        BPMem["bpmem (BPMemory.h)<br/>Blending, TEV, EFB"]
        XFMem["xfmem (XFMemory.h)<br/>Transform, Lighting"]
        CPMem["VertexLoaderManager::g_current_components<br/>Vertex Format"]
    end
    
    subgraph "UID Generation"
        GetPixelShaderUid["GetPixelShaderUid()"]
        GetVertexShaderUid["GetVertexShaderUid()"]
        GetGeometryShaderUid["GetGeometryShaderUid()"]
    end
    
    subgraph "UID Structures"
        PixelUID["pixel_shader_uid_data<br/>- genMode_numtevstages<br/>- genMode_numtexgens<br/>- alpha_test<br/>- fog settings<br/>- stagehash[16]"]
        VertexUID["vertex_shader_uid_data<br/>- numTexGens<br/>- components<br/>- lighting config<br/>- texMtxInfo"]
        GeometryUID["geometry_shader_uid_data<br/>- primitive_type<br/>- numTexGens"]
    end
    
    BPMem --> GetPixelShaderUid
    XFMem --> GetVertexShaderUid
    XFMem --> GetGeometryShaderUid
    CPMem --> GetVertexShaderUid
    
    GetPixelShaderUid --> PixelUID
    GetVertexShaderUid --> VertexUID
    GetGeometryShaderUid --> GeometryUID
```

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304](), [Source/Core/VideoCommon/VertexShaderGen.cpp:17-75](), [Source/Core/VideoCommon/GeometryShaderGen.cpp:37-46]()

### UID Data Structures

| Shader Type | UID Structure | Key Fields |
|------------|---------------|------------|
| Pixel | `pixel_shader_uid_data` | `genMode_numtevstages`, `genMode_numtexgens`, `alpha_test_comp0/comp1`, `fog_fsel`, `ztest`, `stagehash[16]` (TEV stage configs) |
| Vertex | `vertex_shader_uid_data` | `numTexGens`, `components` (vertex attributes), `lighting` (per-vertex lighting), `texMtxInfo` |
| Geometry | `geometry_shader_uid_data` | `primitive_type`, `numTexGens` |
| Pixel Uber | `pixel_ubershader_uid_data` | `num_texgens`, `early_depth`, `per_pixel_depth`, `uint_output` |
| Vertex Uber | `vertex_ubershader_uid_data` | `num_texgens` |

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.h:24-159](), [Source/Core/VideoCommon/VertexShaderGen.h:43-98](), [Source/Core/VideoCommon/GeometryShaderGen.h:17-35](), [Source/Core/VideoCommon/UberShaderPixel.cpp:19-36]()

## Shader Generation Pipeline

```mermaid
graph LR
    subgraph "State Capture"
        ReadState["Read GPU State<br/>bpmem / xfmem"]
    end
    
    subgraph "UID Creation"
        GenUID["Generate UID<br/>GetPixelShaderUid()<br/>GetVertexShaderUid()"]
        ClearBits["ClearUnusedPixelShaderUidBits()"]
    end
    
    subgraph "Code Generation"
        GenCode["GeneratePixelShaderCode()<br/>GenerateVertexShaderCode()<br/>GenerateGeometryShaderCode()"]
        ShaderCode["ShaderCode class<br/>(string buffer)"]
    end
    
    subgraph "Backend Compilation"
        OGL_Cache["ProgramShaderCache (OGL)<br/>CompileShader()"]
        CompiledShader["AbstractShader"]
    end
    
    ReadState --> GenUID
    GenUID --> ClearBits
    ClearBits --> GenCode
    GenCode --> ShaderCode
    ShaderCode --> OGL_Cache
    OGL_Cache --> CompiledShader
```

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.cpp:748-928](), [Source/Core/VideoCommon/VertexShaderGen.cpp:346-818](), [Source/Core/VideoBackends/OGL/ProgramShaderCache.cpp:89-174]()

### Generation Functions

The primary shader generation functions follow this pattern:

1. **UID Generation**: Functions like `GetPixelShaderUid()` at [Source/Core/VideoCommon/PixelShaderGen.cpp:165-304]() read current `bpmem` and `xfmem` state and pack it into a `ShaderUid` structure.
2. **Code Generation**: Functions like `GeneratePixelShaderCode()` at [Source/Core/VideoCommon/PixelShaderGen.cpp:748-1566]() generate shader source code by writing to a `ShaderCode` object.
3. **Backend Compilation**: The generated code is passed to backend-specific caches (e.g., `ProgramShaderCache` in OpenGL) to be compiled into an `AbstractShader`.

## Pixel Shader Generation

Pixel shaders emulate the GameCube/Wii's Texture Environment (TEV) unit, which combines textures, rasterized colors, and constant colors through multiple programmable stages (up to 16).

### TEV Stage Configuration

The TEV stage processing is emulated by mapping GameCube registers to shader inputs using lookup tables:

- `tev_ksel_table_c/a`: Maps constant color selections (K0-K3, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:38-106]().
- `tev_c_input_table`: Maps color inputs (CPREV, TEXC, RASC, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:108-125]().
- `tev_a_input_table`: Maps alpha inputs (APREV, TEXA, RASA, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:127-136]().

### Key Pixel Shader Components

| Component | Function | Implementation Detail |
|-----------|----------|-----------------------|
| TEV Stage Loop | `WriteStage()` | Iterates through `genMode_numtevstages` to generate combiner logic [Source/Core/VideoCommon/PixelShaderGen.cpp:1192-1566](). |
| Texture Sampling | `sampleTexture()` | Handles texture lookups, including coordinate wrapping and indirect offsets [Source/Core/VideoCommon/PixelShaderGen.cpp:547-727](). |
| Alpha Test | `WriteAlphaTest()` | Emulates `alpha_test` register logic (Greater, Less, Equal, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:1622-1731](). |
| Fog | `WriteFog()` | Implements hardware fog types (Linear, Exp, Exp2, etc.) [Source/Core/VideoCommon/PixelShaderGen.cpp:1733-1814](). |
| Depth | Per-pixel depth | Handles `ztex_op` and depth range calculations [Source/Core/VideoCommon/PixelShaderGen.cpp:1057-1095](). |

**Sources**: [Source/Core/VideoCommon/PixelShaderGen.cpp:1192-1814]()

## Vertex Shader Generation

Vertex shaders handle coordinate transformations, texture coordinate generation (TexGen), and per-vertex lighting calculations.

### Transform and Matrix Management

The vertex shader generator creates helper functions for common transformations based on `xfmem` matrices:

- `dolphin_position_matrix()`: Selects between shared or per-vertex matrices using `I_TRANSFORMMATRICES` [Source/Core/VideoCommon/VertexShaderGen.cpp:102-126]().
- `dolphin_normal_matrix()`: Handles normal transformation matrices [Source/Core/VideoCommon/VertexShaderGen.cpp:133-158]().
- `dolphin_transform_texcoord{i}()`: Implements texture coordinate generation types like `Regular`, `EmbossMap`, and `Color` [Source/Core/VideoCommon/VertexShaderGen.cpp:167-232]().

### Vertex Shader Manager

The `VertexShaderManager` class coordinates the constant buffers used by vertex shaders:
- `LoadProjectionMatrix()`: Converts `xfmem.projection` state into a `Matrix44` [Source/Core/VideoCommon/VertexShaderManager.cpp:41-120]().
- `SetConstants()`: Syncs `xfmem` matrices (position and normal) to the `constants` buffer [Source/Core/VideoCommon/VertexShaderManager.cpp:164-210]().

**Sources**: [Source/Core/VideoCommon/VertexShaderGen.cpp:102-232](), [Source/Core/VideoCommon/VertexShaderManager.cpp:41-210]()

## Geometry Shader Generation

Geometry shaders are used for primitive expansion (points/lines to triangles), stereoscopic rendering, and wireframe visualization.

- **Primitive Types**: Supports `Points`, `Lines`, `Triangles`, and `TriangleStrip` [Source/Core/VideoCommon/GeometryShaderGen.cpp:14-28]().
- **Expansion**: Points and lines are expanded into quads or line strips using `GenerateLineOffset` [Source/Core/VideoCommon/GeometryShaderGen.cpp:158-190]().
- **Stereo**: When stereo is enabled, the geometry shader can duplicate primitives for the left/right eyes using `InstanceID` or explicit loops [Source/Core/VideoCommon/GeometryShaderGen.cpp:192-220]().

**Sources**: [Source/Core/VideoCommon/GeometryShaderGen.cpp:55-312]()

## Ubershader System

Ubershaders provide a fallback for asynchronous compilation by using runtime branching instead of compile-time specialization.

### Ubershader Implementation

- **Pixel Ubershader**: The `GenPixelShader` function generates a massive shader that reads TEV configuration from uniforms (`UBERBlock`) rather than hardcoding them [Source/Core/VideoCommon/UberShaderPixel.cpp:57-926]().
- **Dynamic Selection**: Helper functions like `selectTexCoord` use `switch` statements to pick the correct coordinate at runtime [Source/Core/VideoCommon/UberShaderPixel.cpp:172-324]().
- **Depth Emulation**: Handles early/late depth testing dynamically based on `uid_data->early_depth` [Source/Core/VideoCommon/UberShaderPixel.cpp:66-67]().

**Sources**: [Source/Core/VideoCommon/UberShaderPixel.cpp:57-926]()

## Software Renderer TEV Emulation

In the software backend, TEV logic is implemented in C++ rather than generated shader code:
- `Tev::Draw()`: The main entry point for software pixel processing [Source/Core/VideoBackends/Software/Tev.cpp:381-482]().
- `DrawColorRegular()` / `DrawAlphaRegular()`: Implements the standard TEV combiner equation `d + lerp(a, b, c)` [Source/Core/VideoBackends/Software/Tev.cpp:80-155]().
- `DrawColorCompare()` / `DrawAlphaCompare()`: Implements TEV comparison modes [Source/Core/VideoBackends/Software/Tev.cpp:101-191]().

**Sources**: [Source/Core/VideoBackends/Software/Tev.cpp:80-482]()

## Texture Conversion Shaders

Specialized shaders are generated for EFB (Embedded Framebuffer) to RAM copies and format conversions:
- `TextureConversionShaderTiled`: Generates shaders to convert EFB formats (RGBA8, RGB565, etc.) to texture formats [Source/Core/VideoCommon/TextureConversionShader.cpp:19-100]().
- `SampleEFB()`: Implements the copy filter, gamma correction, and YUV conversion during EFB copies [Source/Core/VideoCommon/TextureConversionShader.cpp:142-184]().

**Sources**: [Source/Core/VideoCommon/TextureConversionShader.cpp:19-184]()

---

