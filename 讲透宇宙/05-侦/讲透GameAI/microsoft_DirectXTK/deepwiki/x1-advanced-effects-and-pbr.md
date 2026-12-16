<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Advanced Effects and PBR · fetched 2026-11-12 -->

# Advanced Effects and PBR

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



This document covers DirectXTK's advanced rendering effects and Physically Based Rendering (PBR) capabilities. These effects extend beyond the basic lighting and texturing covered in [Built-in Effects](#3.2.1) to provide sophisticated material rendering, surface detail enhancement, and post-processing capabilities.

For information about basic effects like `BasicEffect` and `SkinnedEffect`, see [Built-in Effects](#3.2.1). For details about effect creation and management, see [Effect Factories](#3.2.2).

## PBR Effects System

The PBR (Physically Based Rendering) effects system provides industry-standard material rendering based on metallic-roughness workflows commonly used in modern game engines and 3D content creation tools.

```mermaid
graph TB
    subgraph "PBR Effect Classes"
        PBR["PBREffect"]
        SPBR["SkinnedPBREffect"]
    end
    
    subgraph "PBR Textures"
        ALB["Albedo Texture"]
        NRM["Normal Texture"] 
        RMA["RMA Texture<br/>(Roughness/Metallic/AO)"]
        EMI["Emissive Texture"]
    end
    
    subgraph "IBL Textures"
        RAD["Radiance Texture<br/>(Environment Map)"]
        IRR["Irradiance Texture<br/>(Diffuse IBL)"]
    end
    
    subgraph "Material Properties"
        ALB_CONST["Constant Albedo"]
        MET_CONST["Constant Metallic"]
        ROU_CONST["Constant Roughness"]
    end
    
    PBR --> ALB
    PBR --> NRM
    PBR --> RMA
    PBR --> EMI
    PBR --> RAD
    PBR --> IRR
    PBR --> ALB_CONST
    PBR --> MET_CONST
    PBR --> ROU_CONST
    
    SPBR --> PBR
```

### Core PBR Implementation

The `PBREffect` class implements physically based shading using the metallic-roughness workflow. It supports both textured and constant material properties, Image-Based Lighting (IBL), and optional features like instancing and velocity generation for motion blur.

```mermaid
graph LR
    subgraph "PBREffect Features"
        A["SetSurfaceTextures()"]
        B["SetIBLTextures()"] 
        C["SetConstantAlbedo()"]
        D["SetConstantMetallic()"]
        E["SetConstantRoughness()"]
        F["SetVelocityGeneration()"]
        G["SetInstancingEnabled()"]
    end
    
    subgraph "Shader Permutations"
        H["VSConstant"]
        I["VSConstantInst"] 
        J["VSSkinned"]
        K["PSTextured"]
        L["PSTexturedEmissive"]
        M["PSTexturedVelocity"]
    end
    
    A --> K
    B --> K
    C --> H
    F --> M
    G --> I
```

The PBR constant buffer layout supports directional lighting, IBL parameters, and material properties:

- **Albedo**: Base color of the material
- **Metallic**: Controls whether the material behaves like a metal (1.0) or dielectric (0.0)
- **Roughness**: Surface roughness affecting specular reflections
- **Radiance Mip Levels**: Number of mip levels in the environment map for varying roughness

Sources: [Src/PBREffect.cpp:26-48](), [Inc/Effects.h:722-806]()

### PBR Factory Integration

The `PBREffectFactory` creates PBR effects from material descriptions, automatically mapping standard material properties to PBR parameters and loading appropriate textures.

```mermaid
graph TB
    subgraph "PBREffectFactory Process"
        INFO["EffectInfo"]
        FACTORY["PBREffectFactory"]
        EFFECT["PBREffect"]
    end
    
    subgraph "Texture Loading"
        DIFF["info.diffuseTexture → Albedo"]
        NORM["info.normalTexture → Normal"]
        SPEC["info.specularTexture → RMA"]
        EMIS["info.emissiveTexture → Emissive"]
    end
    
    subgraph "Property Mapping"
        ROUGH["specularPower → roughness"]
        COLOR["diffuseColor → albedo"]
        ALPHA["alpha → transparency"]
    end
    
    INFO --> FACTORY
    FACTORY --> DIFF
    FACTORY --> NORM
    FACTORY --> SPEC
    FACTORY --> EMIS
    FACTORY --> ROUGH
    FACTORY --> COLOR
    FACTORY --> ALPHA
    FACTORY --> EFFECT
```

Sources: [Src/PBREffectFactory.cpp:23-86](), [Src/PBREffectFactory.cpp:88-205]()

## Normal Mapping Effects

Normal mapping effects add surface detail through per-pixel normal perturbation, creating the illusion of complex surface geometry without additional vertices.

### NormalMapEffect Implementation

The `NormalMapEffect` extends basic lighting with normal map support and optional specular maps. It supports vertex colors, biased normals, instancing, and skeletal animation through `SkinnedNormalMapEffect`.

```mermaid
graph TB
    subgraph "Normal Map Effect Features"
        A["SetTexture()"]
        B["SetNormalTexture()"]
        C["SetSpecularTexture()"]
        D["SetBiasedVertexNormals()"]
        E["SetInstancingEnabled()"]
    end
    
    subgraph "Shader Variations"
        F["VSNormalPixelLightingTx"]
        G["VSNormalPixelLightingTxInst"]
        H["VSSkinnedPixelLightingTx"]
        I["PSNormalPixelLightingTx"]
        J["PSNormalPixelLightingTxNoFog"]
        K["PSNormalPixelLightingTxNoSpec"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> F
    E --> G
```

The effect binds three textures simultaneously: diffuse (albedo), normal map, and optional specular map. The pixel shader samples the normal map to perturb surface normals for lighting calculations.

Sources: [Src/NormalMapEffect.cpp:414-425](), [Inc/Effects.h:617-718]()

### Normal Map Shader Permutations

The normal mapping system uses 40 shader permutations to handle different feature combinations efficiently:

- **Vertex Color**: Optional per-vertex color blending
- **Biased Normals**: Support for compressed normal formats
- **Fog**: Optional fog calculation
- **Specular**: Optional specular mapping
- **Instancing**: Hardware instancing support
- **Skinning**: Skeletal animation support

Sources: [Src/NormalMapEffect.cpp:334-377](), [Src/NormalMapEffect.cpp:172-287]()

## Environment Mapping Effects

Environment mapping effects simulate reflective surfaces by sampling environment textures based on reflection vectors.

### EnvironmentMapEffect Features

The `EnvironmentMapEffect` supports multiple environment mapping techniques with Fresnel reflection control and integration with standard lighting models.

```mermaid
graph TB
    subgraph "Environment Map Types"
        CUBE["Mapping_Cube"]
        SPHERE["Mapping_Sphere"] 
        DUAL["Mapping_DualParabola"]
    end
    
    subgraph "Environment Features"
        A["SetEnvironmentMap()"]
        B["SetEnvironmentMapAmount()"]
        C["SetEnvironmentMapSpecular()"]
        D["SetFresnelFactor()"]
        E["SetMode()"]
    end
    
    subgraph "Lighting Integration"
        F["Per-Pixel Lighting"]
        G["Vertex Lighting"]
        H["One Light Optimization"]
    end
    
    A --> CUBE
    A --> SPHERE
    A --> DUAL
    E --> CUBE
    E --> SPHERE
    E --> DUAL
    B --> F
    C --> F
    D --> F
```

The effect combines environment mapping with traditional lighting, allowing fine control over reflection intensity and Fresnel effects. Different mapping modes optimize for various environment texture formats.

Sources: [Src/EnvironmentMapEffect.cpp:358-420](), [Inc/Effects.h:356-433]()

### Environment Map Shader Architecture

Environment mapping uses 56 shader permutations to handle the combination of mapping modes, lighting configurations, and feature flags:

```mermaid
graph LR
    subgraph "Mapping Modes"
        A["Cube Maps"]
        B["Sphere Maps"]
        C["Dual-Parabola Maps"]
    end
    
    subgraph "Lighting Modes" 
        D["Per-Pixel"]
        E["Per-Vertex"]
        F["One Light"]
    end
    
    subgraph "Feature Flags"
        G["Fresnel"]
        H["Specular"]
        I["Fog"]
        J["Biased Normals"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> G
    D --> H
    E --> G
    F --> G
```

Sources: [Src/EnvironmentMapEffect.cpp:440-470](), [Src/EnvironmentMapEffect.cpp:183-345]()

## DGSL Effects System

The DGSL (DirectX Graphics Shader Language) effects system provides integration with Visual Studio's Shader Designer, allowing artists to create custom shaders visually.

### DGSLEffect Implementation

The `DGSLEffect` class serves as a bridge between DirectXTK's effect system and custom pixel shaders created in Visual Studio's Shader Designer.

```mermaid
graph TB
    subgraph "DGSL Effect Features"
        A["Custom Pixel Shader"]
        B["SetTexture(slot)"]
        C["SetUVTransform()"]
        D["SetTime()"]
        E["SetViewport()"]
        F["SetAlphaDiscardEnable()"]
    end
    
    subgraph "DGSL Constant Buffers"
        G["MaterialConstants"]
        H["LightConstants"] 
        I["ObjectConstants"]
        J["MiscConstants"]
        K["BoneConstants"]
    end
    
    subgraph "Texture Support"
        L["MaxTextures = 8"]
        M["BaseTextureOffset = 4"]
    end
    
    A --> G
    B --> L
    C --> I
    D --> J
    E --> J
    F --> A
```

The DGSL system supports up to 8 simultaneous textures and provides comprehensive constant buffer data to custom shaders, including material properties, lighting, transformations, and time-based animation parameters.

Sources: [Src/DGSLEffect.cpp:37-111](), [Inc/Effects.h:512-613]()

### DGSL Factory and Shader Loading

The `DGSLEffectFactory` automatically loads and manages custom pixel shaders, with fallback support for older hardware that doesn't support DGSL features.

```mermaid
graph TB
    subgraph "DGSL Shader Types"
        A["lambert"]
        B["phong"] 
        C["unlit"]
        D["custom.cso"]
    end
    
    subgraph "Fallback Handling"
        E["Feature Level 10.0+"]
        F["Feature Level 9.x"]
        G["Built-in Fallback"]
    end
    
    subgraph "Shader Loading"
        H["CreatePixelShader()"]
        I["Shader Cache"]
        J["File System"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    F --> G
    E --> H
    H --> I
    I --> J
```

Sources: [Src/DGSLEffectFactory.cpp:176-375](), [Src/DGSLEffectFactory.cpp:470-525]()

## Post-Processing Effects

DirectXTK includes a comprehensive post-processing pipeline for screen-space effects like tone mapping, bloom, and color grading.

### Post-Processing Architecture

The post-processing system uses a common interface `IPostProcess` with specialized implementations for different effect categories.

```mermaid
graph TB
    subgraph "Post-Process Types"
        A["BasicPostProcess"]
        B["ToneMapPostProcess"]
        C["DualPostProcess"]
    end
    
    subgraph "Basic Effects"
        D["Copy"]
        E["Monochrome"]
        F["Sepia"]
        G["DownScale_2x2"]
        H["DownScale_4x4"]
        I["GaussianBlur_5x5"]
        J["BloomExtract"]
        K["BloomBlur"]
    end
    
    subgraph "Tone Mapping"
        L["Linear"]
        M["Reinhard"]
        N["ACES Filmic"]
        O["HDR10"]
    end
    
    subgraph "Dual Process"
        P["Merge"]
        Q["BloomCombine"]
    end
    
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    
    B --> L
    B --> M
    B --> N
    B --> O
    
    C --> P
    C --> Q
```

### Tone Mapping Implementation

The `ToneMapPostProcess` provides HDR to SDR conversion with multiple tone mapping operators and color space transformations.

```mermaid
graph LR
    subgraph "Tone Map Operators"
        A["Copy"]
        B["Saturate"]
        C["Reinhard"]
        D["ACES Filmic"]
    end
    
    subgraph "Output Formats"
        E["Linear"]
        F["sRGB Gamma"]
        G["ST.2084 HDR10"]
    end
    
    subgraph "Color Transformations"
        H["Rec.709 → Rec.2020"]
        I["DCI-P3 → Rec.2020"] 
        J["Rec.709 → DCI-P3"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> G
    E --> H
    F --> I
    G --> J
```

Sources: [Src/ToneMapPostProcess.cpp:36-70](), [Inc/PostProcess.h:133-230]()

## Advanced Effect Integration

All advanced effects integrate with DirectXTK's unified effect system through common interfaces and shared infrastructure.

### Effect Factory Hierarchy

The effect factory system provides a unified interface for creating effects while allowing specialized factories for advanced features.

```mermaid
graph TB
    subgraph "Factory Hierarchy"
        A["IEffectFactory"]
        B["EffectFactory"]
        C["DGSLEffectFactory"]
        D["PBREffectFactory"]
    end
    
    subgraph "Common Services"
        E["CreateTexture()"]
        F["SetDirectory()"]
        G["SetSharing()"]
        H["ReleaseCache()"]
    end
    
    subgraph "Specialized Creation"
        I["CreateEffect()"]
        J["CreateDGSLEffect()"]
        K["CreatePixelShader()"]
    end
    
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    B --> I
    C --> J
    C --> K
    D --> I
```

### Shared Resource Management

Advanced effects share common infrastructure for device resources, shader caching, and texture management through the `SharedResourcePool` system.

Sources: [Src/EffectFactory.cpp:61-117](), [Src/DGSLEffectFactory.cpp:29-78](), [Src/PBREffectFactory.cpp:88-140]()

Advanced effects in DirectXTK provide the foundation for modern rendering techniques while maintaining compatibility with the toolkit's simple, easy-to-use design philosophy. These effects can be combined and layered to achieve sophisticated visual results suitable for contemporary game development and visualization applications.

---

