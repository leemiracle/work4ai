<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Built-in Effects · fetched 2026-11-12 -->

# Built-in Effects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/Effects.h
- Inc/PostProcess.h
- Src/AlphaTestEffect.cpp
- Src/BasicEffect.cpp
- Src/BasicPostProcess.cpp
- Src/CommonStates.cpp
- Src/DGSLEffect.cpp
- Src/DGSLEffectFactory.cpp
- Src/DebugEffect.cpp
- Src/DualPostProcess.cpp
- Src/DualTextureEffect.cpp
- Src/EffectFactory.cpp
- Src/EnvironmentMapEffect.cpp
- Src/NormalMapEffect.cpp
- Src/PBREffect.cpp
- Src/PBREffectFactory.cpp
- Src/SkinnedEffect.cpp
- Src/ToneMapPostProcess.cpp

</details>



This document covers DirectXTK's built-in rendering effects system, which provides a collection of pre-implemented shaders for common rendering scenarios. These effects handle vertex and pixel shader management, constant buffer updates, and state management for various rendering techniques including basic lighting, texturing, skinning, environment mapping, and physically-based rendering.

For information about effect factories that create and manage these effects, see [Effect Factories](#3.2.2). For advanced effects and PBR workflows, see [Advanced Effects and PBR](#3.2.3). For post-processing effects, see [Post-Processing Effects](#3.4).

## Effect Interface Architecture

DirectXTK's effects system is built around a hierarchy of interfaces that define common capabilities. The `IEffect` base interface provides the core functionality, while additional interfaces add specific features like lighting, fog, and skeletal animation.

### Core Effect Interfaces

```mermaid
classDiagram
    class IEffect {
        +Apply(deviceContext)
        +GetVertexShaderBytecode()
    }
    
    class IEffectMatrices {
        +SetWorld(matrix)
        +SetView(matrix) 
        +SetProjection(matrix)
        +SetMatrices(world, view, projection)
    }
    
    class IEffectLights {
        +SetLightingEnabled(bool)
        +SetPerPixelLighting(bool)
        +SetAmbientLightColor(color)
        +SetLightEnabled(whichLight, bool)
        +SetLightDirection(whichLight, direction)
        +SetLightDiffuseColor(whichLight, color)
        +SetLightSpecularColor(whichLight, color)
        +EnableDefaultLighting()
        MaxDirectionalLights: 3
    }
    
    class IEffectFog {
        +SetFogEnabled(bool)
        +SetFogStart(float)
        +SetFogEnd(float)
        +SetFogColor(color)
    }
    
    class IEffectSkinning {
        +SetWeightsPerVertex(int)
        +SetBoneTransforms(transforms, count)
        +ResetBoneTransforms()
        MaxBones: 72
    }
    
    IEffect <|-- IEffectMatrices
    IEffect <|-- IEffectLights
    IEffect <|-- IEffectFog
    IEffect <|-- IEffectSkinning
```

Sources: [Inc/Effects.h:57-168]()

### Effect Implementation Hierarchy

```mermaid
classDiagram
    class BasicEffect {
        +SetDiffuseColor(color)
        +SetEmissiveColor(color)
        +SetSpecularColor(color)
        +SetSpecularPower(float)
        +SetAlpha(float)
        +SetVertexColorEnabled(bool)
        +SetTextureEnabled(bool)
        +SetTexture(srv)
        +SetBiasedVertexNormals(bool)
    }
    
    class AlphaTestEffect {
        +SetDiffuseColor(color)
        +SetAlpha(float)
        +SetVertexColorEnabled(bool)
        +SetTexture(srv)
        +SetAlphaFunction(func)
        +SetReferenceAlpha(int)
    }
    
    class DualTextureEffect {
        +SetDiffuseColor(color)
        +SetAlpha(float)
        +SetVertexColorEnabled(bool)
        +SetTexture(srv)
        +SetTexture2(srv)
    }
    
    class EnvironmentMapEffect {
        +SetDiffuseColor(color)
        +SetEmissiveColor(color)
        +SetAlpha(float)
        +SetTexture(srv)
        +SetEnvironmentMap(srv)
        +SetMode(mapping)
        +SetEnvironmentMapAmount(float)
        +SetEnvironmentMapSpecular(color)
        +SetFresnelFactor(float)
        +SetBiasedVertexNormals(bool)
    }
    
    class SkinnedEffect {
        +SetDiffuseColor(color)
        +SetEmissiveColor(color)
        +SetSpecularColor(color)
        +SetSpecularPower(float)
        +SetAlpha(float)
        +SetTexture(srv)
        +SetBiasedVertexNormals(bool)
    }
    
    IEffect <|.. BasicEffect
    IEffectMatrices <|.. BasicEffect
    IEffectLights <|.. BasicEffect
    IEffectFog <|.. BasicEffect
    
    IEffect <|.. AlphaTestEffect
    IEffectMatrices <|.. AlphaTestEffect
    IEffectFog <|.. AlphaTestEffect
    
    IEffect <|.. DualTextureEffect
    IEffectMatrices <|.. DualTextureEffect
    IEffectFog <|.. DualTextureEffect
    
    IEffect <|.. EnvironmentMapEffect
    IEffectMatrices <|.. EnvironmentMapEffect
    IEffectLights <|.. EnvironmentMapEffect
    IEffectFog <|.. EnvironmentMapEffect
    
    IEffect <|.. SkinnedEffect
    IEffectMatrices <|.. SkinnedEffect
    IEffectLights <|.. SkinnedEffect
    IEffectFog <|.. SkinnedEffect
    IEffectSkinning <|.. SkinnedEffect
```

Sources: [Inc/Effects.h:172-509]()

## Core Rendering Effects

### BasicEffect

`BasicEffect` is the most versatile effect, supporting texture mapping, vertex coloring, directional lighting, and fog. It serves as the foundation for most standard rendering scenarios and implements all major effect interfaces except skinning.

**Key Features:**
- Up to 3 directional lights with diffuse and specular components
- Optional texture mapping with biased vertex normal support
- Vertex coloring support
- Fog rendering (linear distance-based)
- Per-pixel or per-vertex lighting modes
- Material properties (diffuse, emissive, specular color and power)

**Shader Permutations:** 56 different combinations based on lighting mode, texture usage, vertex colors, fog, and normal compression.

Sources: [Inc/Effects.h:172-240](), [Src/BasicEffect.cpp:51-74]()

### AlphaTestEffect

`AlphaTestEffect` provides per-pixel alpha testing functionality for handling transparency with binary visibility decisions. It's optimized for scenarios where pixels should be either fully opaque or fully transparent.

**Key Features:**
- Configurable alpha comparison functions (less, greater, equal, etc.)
- Reference alpha value for comparison threshold
- Vertex color and fog support
- Optimized for alpha-tested transparency

**Alpha Test Functions:** Supports all D3D11 comparison functions including `D3D11_COMPARISON_GREATER`, `D3D11_COMPARISON_EQUAL`, etc.

Sources: [Inc/Effects.h:245-297](), [Src/AlphaTestEffect.cpp:52-61]()

### DualTextureEffect

`DualTextureEffect` enables two-layer multitexturing, commonly used for lightmaps, detail textures, or texture blending scenarios. It does not support lighting calculations, focusing on texture combination operations.

**Key Features:**
- Two texture inputs with configurable blending
- Vertex color support for additional color variation
- Fog support
- Optimized for lightmap and detail texture scenarios

Sources: [Inc/Effects.h:302-351](), [Src/DualTextureEffect.cpp:40-61]()

## Advanced Built-in Effects

### EnvironmentMapEffect

`EnvironmentMapEffect` implements reflection mapping using environment maps. It supports multiple environment map formats and provides sophisticated reflection calculations with Fresnel effects.

**Environment Map Types:**
- `Mapping_Cube` - Cubic environment maps
- `Mapping_Sphere` - Spherical environment maps  
- `Mapping_DualParabola` - Dual-parabola maps (requires Feature Level 10.0)

**Key Features:**
- Configurable environment map contribution amount
- Fresnel factor for realistic reflection falloff
- Specular reflection calculations
- Integration with directional lighting
- Biased vertex normal support

Sources: [Inc/Effects.h:356-433](), [Src/EnvironmentMapEffect.cpp:58-82]()

### SkinnedEffect

`SkinnedEffect` extends `BasicEffect` with skeletal animation support for animated characters and objects. It handles bone matrix transformations and supports multiple bone influences per vertex.

**Key Features:**
- Up to 72 bone matrices
- Configurable weights per vertex (1, 2, or 4)
- Full lighting and material support from BasicEffect
- Biased vertex normal support for compressed normals
- Automatic bone matrix management

**Bone Limitations:** Maximum of 72 bones (`MaxBones = 72`) with up to 4 bone influences per vertex.

Sources: [Inc/Effects.h:438-509](), [Src/SkinnedEffect.cpp:53-74]()

### NormalMapEffect and PBREffect

These effects represent the most advanced rendering capabilities in DirectXTK:

**NormalMapEffect** extends BasicEffect with normal mapping and optional specular mapping support, requiring Feature Level 10.0 or later.

**PBREffect** implements physically-based rendering with image-based lighting, supporting:
- Metallic/roughness workflow
- IBL (Image-Based Lighting) with radiance and irradiance maps
- Emissive textures
- Velocity buffer generation for motion blur

Sources: [Inc/Effects.h:617-718](), [Inc/Effects.h:722-806]()

## Effect Application Pipeline

```mermaid
flowchart TD
    A["Application Code"] --> B["Effect.SetXXX() Methods"]
    B --> C["Effect Implementation"]
    C --> D["Dirty Flags Update"]
    D --> E["Effect.Apply(deviceContext)"]
    
    E --> F["Update Constant Buffers"]
    E --> G["Set Vertex/Pixel Shaders"]
    E --> H["Bind Textures"]
    E --> I["Set Render States"]
    
    F --> J["GPU Constant Buffers"]
    G --> K["GPU Shader Pipeline"]
    H --> L["GPU Texture Units"]
    I --> M["GPU Render State"]
    
    J --> N["Draw Call Execution"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Rendered Output"]
```

Sources: [Src/BasicEffect.cpp:520-580](), [Src/EffectCommon.h]()

## Shader Permutation System

DirectXTK effects use a sophisticated shader permutation system to provide optimal performance by only including required features in each shader variant.

```mermaid
graph TD
    A["Effect Configuration"] --> B["GetCurrentShaderPermutation()"]
    B --> C["Vertex Shader Index"]
    B --> D["Pixel Shader Index"]
    
    C --> E["VertexShaderBytecode Array"]
    D --> F["PixelShaderBytecode Array"]
    
    E --> G["Cached Vertex Shader"]
    F --> H["Cached Pixel Shader"]
    
    G --> I["deviceContext.VSSetShader()"]
    H --> J["deviceContext.PSSetShader()"]
    
    subgraph "Permutation Factors"
        K["Lighting Mode"]
        L["Texture Usage"]
        M["Vertex Colors"]
        N["Fog Enable"]
        O["Feature Flags"]
    end
    
    K --> B
    L --> B
    M --> B
    N --> B
    O --> B
```

**Example Permutation Factors:**
- **BasicEffect**: 56 permutations covering lighting modes, textures, vertex colors, fog, and normal compression
- **SkinnedEffect**: 36 permutations for bone counts, lighting, and fog combinations
- **EnvironmentMapEffect**: 56 permutations for mapping types, lighting, and feature combinations

Sources: [Src/BasicEffect.cpp:324-390](), [Src/SkinnedEffect.cpp:290-320](), [Src/EnvironmentMapEffect.cpp:400-450]()

---

