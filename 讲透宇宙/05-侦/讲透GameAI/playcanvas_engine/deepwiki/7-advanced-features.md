<!-- source: DeepWiki mcp.deepwiki.com · repo playcanvas/engine · page 7 Advanced Features · fetched 2026-11-12 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/framework/application.js
- src/framework/components/camera/component.js
- src/framework/components/camera/data.js
- src/framework/components/camera/system.js
- src/framework/components/light/component.js
- src/framework/components/light/data.js
- src/framework/components/light/system.js
- src/framework/components/model/component.js
- src/framework/components/model/data.js
- src/framework/components/model/system.js
- src/scene/camera.js
- src/scene/light.js
- src/scene/mesh.js
- src/scene/model.js
- src/scene/scene.js
- src/scene/skin.js

</details>



This page documents advanced rendering techniques and specialized features of the PlayCanvas Engine that extend beyond basic scene rendering. These features enable sophisticated visual effects, performance optimizations, and physically-accurate rendering.

For batching and draw call optimization techniques, see [Batching and Optimization](#7.2). For gaussian splat rendering, see [Gaussian Splatting](#7.1). For standard material properties and shader generation, see [Materials](#3.6) and [Shader System](#3.5).

## Overview

The engine provides several advanced rendering capabilities:

- **Clustered Lighting**: Efficient rendering of hundreds of dynamic lights
- **Advanced Shadow Techniques**: VSM, PCF, PCSS, and cascaded shadow maps
- **Lightmapping**: Runtime baking of static lighting into textures
- **Skeletal Animation**: Skinning with bone AABBs and morph targets
- **Custom Shader Passes**: Specialized rendering modes with shader variants
- **Physical Units**: Physically-based light intensity and camera exposure
- **Environment Lighting**: Image-based lighting with prefiltered cubemaps

## Clustered Lighting

Clustered lighting enables efficient rendering of hundreds of dynamic lights by subdividing the camera frustum into clusters and assigning lights to clusters. This is enabled by default and is the only lighting mode supported on WebGPU.

### Architecture

```mermaid
graph TB
    Scene["Scene<br/>_clusteredLightingEnabled"]
    LightingParams["LightingParams<br/>scene/lighting/lighting-params.js"]
    Lights["Light Instances<br/>scene/light.js"]
    Camera["Camera<br/>Renders Scene"]
    
    Scene -->|"lighting property"| LightingParams
    Lights -->|"clusteredFlags<br/>clusteredData"| LightingParams
    Camera -->|"uses clusters"| LightingParams
    
    LightingParams -->|"cells8, maxLightsPerCell<br/>shadowsEnabled, cookiesEnabled"| Clusters["Light Clusters<br/>3D Grid in Frustum"]
    
    Clusters -->|"culled per cluster"| Rendering["Forward Renderer<br/>Efficient Light Loops"]
    
    style Scene fill:#f9f9f9
    style LightingParams fill:#f9f9f9
    style Clusters fill:#f9f9f9
```

**Clustered Lighting Architecture**

Sources: [src/scene/scene.js:336-339](), [src/scene/scene.js:428-450]()

### Configuration

The Scene exposes clustered lighting configuration through the `lighting` property:

| Property | Type | Description |
|----------|------|-------------|
| `clusteredLightingEnabled` | boolean | Enable/disable clustered lighting (default: true, WebGPU only supports true) |
| `lighting.cells8` | Vec3 | Number of cells in each dimension (8-bit values) |
| `lighting.maxLightsPerCell` | number | Maximum lights per cell (default: 255) |
| `lighting.shadowsEnabled` | boolean | Enable shadow atlas for omni/spot lights |
| `lighting.cookiesEnabled` | boolean | Enable cookie texture atlas |
| `lighting.areaLightsEnabled` | boolean | Enable area light shapes |

```javascript
// Configure clustered lighting
app.scene.lighting.cells8.set(16, 8, 16); // Adjust grid density
app.scene.lighting.maxLightsPerCell = 128; // Limit lights per cell
```

Sources: [src/scene/scene.js:336-339](), [src/framework/components/light/component.js:1-60]()

### Light Properties for Clustering

Each Light stores data for cluster assignment in compressed format:

- `clusteredFlags` - Bitfield encoding light properties (16 bits)
- `clusteredData` - Packed light parameters (Uint32Array[3])
- `clusteredData16` - 16-bit view of clusteredData for efficient encoding

The flags encode: light type, falloff mode, shadow casting, cookie usage, and cookie channel. This data is updated when light properties change and used by the clustering system to efficiently dispatch lights during rendering.

Sources: [src/scene/light.js:159-181](), [src/scene/light.js:408-420]()

## Advanced Shadow Techniques

The engine supports multiple shadow mapping techniques with different quality/performance tradeoffs.

### Shadow Type Comparison

```mermaid
graph LR
    subgraph "Shadow Types"
        PCF1["PCF1<br/>Single Sample<br/>Hard Shadows"]
        PCF3["PCF3<br/>3x3 Filter<br/>Soft Shadows"]
        VSM["VSM<br/>Variance Shadow Map<br/>Blur Filter"]
        PCSS["PCSS<br/>Contact Hardening<br/>Variable Penumbra"]
    end
    
    subgraph "Quality vs Performance"
        PCF1 -->|"Fastest"| Perf1["Low Cost"]
        PCF3 -->|"Balanced"| Perf2["Medium Cost"]
        VSM -->|"Smooth Blur"| Perf3["Medium-High Cost"]
        PCSS -->|"Realistic"| Perf4["Highest Cost"]
    end
    
    subgraph "Format Support"
        PCF1 -.->|"16F or 32F"| Formats1["Depth Texture"]
        PCF3 -.->|"16F or 32F"| Formats2["Depth Texture"]
        VSM -.->|"16F or 32F"| Formats3["Color Texture"]
        PCSS -.->|"32F only"| Formats4["Filterable Depth"]
    end
```

**Shadow Type Comparison**

Sources: [src/scene/light.js:7-18](), [src/scene/light.js:483-524]()

### Shadow Type Configuration

Shadow types are configured per-light via the `shadowType` property:

| Constant | Description | Requirements |
|----------|-------------|--------------|
| `SHADOW_PCF1_16F` / `SHADOW_PCF1_32F` | Single sample, hard shadows | Basic depth texture |
| `SHADOW_PCF3_16F` / `SHADOW_PCF3_32F` | 3×3 PCF filter, soft shadows | Basic depth texture |
| `SHADOW_VSM_16F` / `SHADOW_VSM_32F` | Variance shadow maps with blur | Half-float or float renderable |
| `SHADOW_PCSS_32F` | PCSS contact hardening | Float filterable textures |

The Light class automatically falls back to supported shadow types based on device capabilities:

```javascript
// Light selects best available shadow type
light.shadowType = SHADOW_PCSS_32F; // Falls back to PCF3 if not supported
```

Sources: [src/scene/light.js:483-524](), [src/framework/components/light/component.js:1-60]()

### Cascaded Shadow Maps (Directional Lights)

Directional lights support cascaded shadow maps (CSM) to improve shadow quality over large distances by splitting the view frustum into multiple cascades.

```mermaid
graph TD
    Frustum["Camera Frustum"]
    Frustum -->|"split by distance"| C1["Cascade 1<br/>Near: High Detail"]
    Frustum -->|"split by distance"| C2["Cascade 2<br/>Medium Distance"]
    Frustum -->|"split by distance"| C3["Cascade 3<br/>Far Distance"]
    Frustum -->|"split by distance"| C4["Cascade 4<br/>Very Far: Low Detail"]
    
    C1 -->|"viewport [0,0,0.5,0.5]"| Atlas["Shadow Atlas<br/>2048x2048"]
    C2 -->|"viewport [0,0.5,0.5,0.5]"| Atlas
    C3 -->|"viewport [0.5,0,0.5,0.5]"| Atlas
    C4 -->|"viewport [0.5,0.5,0.5,0.5]"| Atlas
    
    Atlas --> Shader["Shader Samples<br/>Correct Cascade"]
```

**Cascaded Shadow Maps Layout**

| Property | Type | Description |
|----------|------|-------------|
| `numCascades` | number | Number of cascades (1-4) |
| `cascadeDistribution` | number | Linear (0.0) to logarithmic (1.0) split |
| `cascadeBlend` | number | Blend factor between cascades (0.0-1.0) |
| `shadowDistance` | number | Maximum shadow rendering distance |

Sources: [src/scene/light.js:49-55](), [src/scene/light.js:372-384](), [src/framework/components/light/component.js:385-425]()

### PCSS Soft Shadows

PCSS (Percentage-Closer Soft Shadows) provides realistic contact-hardening shadows where the penumbra size varies based on distance from the shadow caster.

| Property | Type | Description |
|----------|------|-------------|
| `penumbraSize` | number | Size of the penumbra in world units |
| `shadowSamples` | number | Number of PCF samples (quality) |
| `shadowBlockerSamples` | number | Number of blocker search samples |
| `penumbraFalloff` | number | Falloff exponent for penumbra |

The PCSS implementation uses two-stage sampling: blocker search followed by variable-size PCF filtering. The `_softShadowParams` Float32Array stores these parameters for shader access.

Sources: [src/scene/light.js:278-282](), [src/scene/light.js:345-360](), [src/scene/light.js:662-677]()

## Lightmapping

The engine supports runtime lightmap baking, allowing static lighting to be baked into textures for improved performance.

```mermaid
graph TB
    subgraph "Lightmap Configuration"
        Scene["Scene Settings"]
        Scene --> LMSize["lightmapSizeMultiplier<br/>lightmapMaxResolution"]
        Scene --> LMMode["lightmapMode<br/>BAKE_COLOR or BAKE_COLORDIR"]
        Scene --> LMFilter["lightmapFilterEnabled<br/>Bilateral Filter"]
        Scene --> Ambient["ambientBake<br/>ambientBakeNumSamples"]
    end
    
    subgraph "Component Setup"
        Model["ModelComponent"]
        Light["LightComponent"]
        Model --> LMComp["lightmapped: true<br/>castShadowsLightmap: true"]
        Light --> LMLight["bake: true<br/>bakeNumSamples<br/>bakeArea (penumbra)"]
    end
    
    subgraph "Baking Process"
        Lightmapper["Lightmapper<br/>framework/lightmapper"]
        Lightmapper --> Bake["lightmapper.bake()"]
        Bake --> LMTextures["Lightmap Textures<br/>Per-Model UV1"]
    end
    
    Scene --> Lightmapper
    Model --> Lightmapper
    Light --> Lightmapper
    
    LMTextures --> Runtime["Runtime Rendering<br/>Multiplies Lightmap × Material"]
    
    style Scene fill:#f9f9f9
    style Lightmapper fill:#f9f9f9
```

**Lightmap Baking Architecture**

Sources: [src/scene/scene.js:145-236](), [src/framework/components/model/component.js:459-475]()

### Scene Lightmap Settings

| Property | Type | Description |
|----------|------|-------------|
| `lightmapMode` | number | `BAKE_COLOR` or `BAKE_COLORDIR` (with directional info) |
| `lightmapSizeMultiplier` | number | Resolution multiplier (default: 1) |
| `lightmapMaxResolution` | number | Maximum texture size (default: 2048) |
| `lightmapHDR` | boolean | Use HDR format for smoother results |
| `lightmapFilterEnabled` | boolean | Bilateral filter to reduce noise |
| `lightmapFilterRange` | number | Filter spatial range (default: 10) |
| `lightmapFilterSmoothness` | number | Filter color sensitivity (default: 0.2) |

Sources: [src/scene/scene.js:192-236](), [src/scene/scene.js:547-583]()

### Ambient Light Baking

Ambient light from skybox or scene ambient color can be baked into lightmaps:

| Property | Type | Description |
|----------|------|-------------|
| `ambientBake` | boolean | Enable ambient light baking |
| `ambientBakeNumSamples` | number | Hemisphere samples (1-255) |
| `ambientBakeSpherePart` | number | Portion of sphere as light source (0.0-1.0) |
| `ambientBakeOcclusionBrightness` | number | AO brightness adjustment (-1 to 1) |
| `ambientBakeOcclusionContrast` | number | AO contrast adjustment (-1 to 1) |

Sources: [src/scene/scene.js:145-167](), [src/scene/scene.js:382-420]()

### Model Component Lightmap Properties

Components opt into lightmapping:

```javascript
entity.model.lightmapped = true; // Receives baked lighting
entity.model.castShadowsLightmap = true; // Casts shadows during baking
entity.model.lightmapSizeMultiplier = 2.0; // 2x resolution for this model
```

Sources: [src/framework/components/model/component.js:459-475](), [src/framework/components/model/component.js:559-576]()

### Light Baking Properties

Lights configure their contribution to lightmaps:

| Property | Type | Description |
|----------|------|-------------|
| `bake` | boolean | Include in lightmap baking |
| `bakeDir` | boolean | Contribute to directional lightmaps |
| `bakeNumSamples` | number | Samples for this light (1-255) |
| `bakeArea` | number | Penumbra angle for soft shadows (directional only) |

Sources: [src/scene/light.js:212-216](), [src/framework/components/light/component.js:427-467]()

## Skinning and Morphing

The engine supports skeletal animation via skinning and blend shape animation via morph targets.

### Skinning Architecture

```mermaid
graph TB
    subgraph "Skin Data"
        Skin["Skin<br/>scene/skin.js"]
        Skin --> IBP["inverseBindPose: Mat4[]<br/>boneNames: string[]"]
    end
    
    subgraph "Skinning Instance"
        SkinInstance["SkinInstance<br/>scene/skin-instance.js"]
        SkinInstance --> Bones["bones: GraphNode[]<br/>Resolved from names"]
        SkinInstance --> BoneTexture["Bone Texture<br/>Mat4 palette as texture"]
    end
    
    subgraph "Mesh Configuration"
        Mesh["Mesh<br/>scene/mesh.js"]
        Mesh --> BoneAabb["boneAabb: BoundingBox[]<br/>Per-bone bounds"]
        Mesh --> VertexData["SEMANTIC_BLENDINDICES<br/>SEMANTIC_BLENDWEIGHT"]
    end
    
    subgraph "Rendering"
        MeshInstance["MeshInstance<br/>scene/mesh-instance.js"]
        MeshInstance --> SkinInstance
        MeshInstance --> Mesh
        SkinInstance --> Shader["Skinning Shader<br/>Matrix palette lookup"]
    end
    
    Skin -->|"shared"| SkinInstance
    Mesh -->|"shared"| MeshInstance
    
    style Skin fill:#f9f9f9
    style Mesh fill:#f9f9f9
```

**Skinning Data Flow**

Sources: [src/scene/skin.js:1-29](), [src/scene/mesh.js:442-568]()

### Bone AABBs

The Mesh class computes per-bone AABBs to enable efficient culling of skinned objects. These bounds are calculated during initialization and account for morph target deformations if present.

The `_initBoneAabbs` method:
1. Iterates through vertices
2. For each vertex, reads blend weights and indices
3. Expands the AABB of each influencing bone
4. Accounts for maximum morph displacement if morph targets exist
5. Handles normalized position data (INT8, UINT8, INT16, UINT16)

Sources: [src/scene/mesh.js:442-568]()

### Morph Targets

Morph targets (blend shapes) are stored in the Morph class and applied via MorphInstance. The system supports:

- Delta positions, normals, and tangents
- CPU or GPU-based blending
- Multiple morph targets with per-target weights
- Automatic AABB expansion to account for maximum deformation

The Mesh stores a reference to the Morph via the `morph` property (reference counted). Each MeshInstance with morphing has a corresponding MorphInstance that manages blend weights.

Sources: [src/scene/mesh.js:360-382](), [src/framework/components/model/component.js:428-436]()

## Custom Shader Passes

Cameras can use custom shader passes to render with specialized shader variants. This enables effects like rendering to different buffers, using simplified shaders for reflections, or implementing custom rendering techniques.

```mermaid
graph TB
    Camera["CameraComponent"]
    Camera -->|"setShaderPass(name)"| ShaderPass["ShaderPass.allocate()<br/>scene/shader-pass.js"]
    
    ShaderPass --> PassInfo["ShaderPassInfo<br/>name, index, isForward"]
    PassInfo --> Define["Shader Define<br/>e.g., CUSTOM_PASS"]
    
    Camera -->|"shaderPassInfo"| Render["Rendering"]
    
    Material["Material<br/>onUpdateShader callback"]
    Material -->|"options.pass === passId"| ModifyShader["Modify Shader Options<br/>Disable features, etc."]
    
    Render --> Material
    
    style Camera fill:#f9f9f9
    style Material fill:#f9f9f9
```

**Custom Shader Pass Flow**

Sources: [src/framework/components/camera/component.js:144-206]()

### Usage

```javascript
// Create custom shader pass
const passId = camera.setShaderPass('reflection_pass');
// This adds define: REFLECTION_PASS_PASS to shaders

// Modify shader compilation for this pass
material.onUpdateShader = function(options) {
    if (options.pass === passId) {
        // Use simpler shader for reflections
        options.litOptions.normalMapEnabled = false;
        options.litOptions.useSpecular = false;
    }
    return options;
};
```

Available built-in passes include: `SHADERPASS_FORWARD`, `SHADERPASS_ALBEDO`, `SHADERPASS_OPACITY`, `SHADERPASS_WORLDNORMAL`, `SHADERPASS_SPECULARITY`, `SHADERPASS_GLOSS`, `SHADERPASS_METALNESS`, `SHADERPASS_AO`, `SHADERPASS_EMISSION`, `SHADERPASS_LIGHTING`, `SHADERPASS_UV0`.

Sources: [src/framework/components/camera/component.js:144-196]()

## Physical Units

The engine supports physically-based lighting using real-world units for lights and cameras, providing consistent and predictable lighting behavior.

```mermaid
graph LR
    subgraph "Scene Configuration"
        Scene["Scene<br/>physicalUnits: true"]
        Scene --> Exposure["exposure: ignored<br/>Uses camera aperture"]
    end
    
    subgraph "Light Configuration"
        Light["Light<br/>usePhysicalUnits: true"]
        Light --> Lum["luminance (lm/m²)<br/>Replaces intensity"]
        Light --> Area["Light area/angle<br/>Affects luminance"]
    end
    
    subgraph "Camera Configuration"
        Camera["Camera"]
        Camera --> Aperture["aperture (f-stops)<br/>Default: 16"]
        Camera --> Shutter["shutter (seconds)<br/>Default: 1/1000"]
        Camera --> ISO["sensitivity (ISO)<br/>Default: 1000"]
    end
    
    Scene --> CalcExposure["EV = log2(aperture² / shutter × ISO/100)<br/>Final Exposure"]
    Light --> CalcLuminance["Luminance Calculations<br/>Area light equations"]
    Camera --> CalcExposure
    
    CalcExposure --> Shader["Shader Applies<br/>Physical Exposure"]
    CalcLuminance --> Shader
    
    style Scene fill:#f9f9f9
    style Light fill:#f9f9f9
    style Camera fill:#f9f9f9
```

**Physical Units System**

Sources: [src/scene/scene.js:247-251](), [src/scene/light.js:472-481](), [src/scene/camera.js:407-419]()

### Enabling Physical Units

```javascript
// Enable physical units on scene
app.scene.physicalUnits = true;

// Light now uses luminance instead of intensity
light.usePhysicalUnits = true;
light.luminance = 20000; // lm/m² (typical for sunlight)

// Camera exposure is calculated from physical parameters
camera.aperture = 16; // f/16 (f-stop)
camera.shutter = 1 / 1000; // 1ms exposure time
camera.sensitivity = 1000; // ISO 1000
```

When `physicalUnits` is enabled:
- Light `intensity` is ignored, `luminance` is used instead
- Scene `exposure` is ignored, camera physical parameters determine exposure
- Area light shapes affect the effective luminance
- Spot light cone angle affects luminance (solid angle)

Sources: [src/framework/components/camera/component.js:311-328](), [src/framework/components/light/component.js:212-230](), [src/scene/scene.js:247-251]()

## Environment Lighting

The engine supports image-based lighting (IBL) using prefiltered cubemaps for both specular reflections and diffuse irradiance.

```mermaid
graph TB
    subgraph "Input"
        SkyboxCube["Skybox Cubemap<br/>_skyboxCubeMap"]
        Prefiltered["6 Prefiltered Cubemaps<br/>_prefilteredCubemaps[0-5]"]
    end
    
    subgraph "Environment Atlas"
        EnvAtlas["Environment Atlas<br/>_envAtlas<br/>2D Texture"]
        Internal["_internalEnvAtlas<br/>Generated from cubemaps"]
    end
    
    subgraph "Scene Usage"
        Skybox["Skybox Rendering<br/>skyboxMip, skyboxRotation"]
        IBL["Image-Based Lighting<br/>Specular reflections"]
    end
    
    SkyboxCube -->|"mip 0"| Skybox
    Prefiltered -->|"EnvLighting.generatePrefilteredAtlas()"| Internal
    Internal --> EnvAtlas
    
    EnvAtlas --> IBL
    Prefiltered -->|"or individual cubemaps"| IBL
    
    Scene["Scene Properties"]
    Scene --> SkyInt["skyboxIntensity / skyboxLuminance"]
    Scene --> SkyHigh["skyboxHighlightMultiplier<br/>Enhance bright areas for bloom"]
    Scene --> SkyRot["skyboxRotation: Quat<br/>_skyboxRotationMat3"]
    
    SkyInt --> Skybox
    SkyHigh --> Skybox
    SkyRot --> Skybox
    
    style EnvAtlas fill:#f9f9f9
    style Scene fill:#f9f9f9
```

**Environment Lighting Architecture**

Sources: [src/scene/scene.js:256-268](), [src/scene/scene.js:453-488](), [src/scene/scene.js:585-625]()

### Setting Environment Lighting

The `setSkybox` method accepts an array where:
- `cubemaps[0]` - Base skybox cubemap for rendering (mip 0)
- `cubemaps[1]` - Either an environment atlas texture or the first prefiltered cubemap
- `cubemaps[2-6]` - Remaining prefiltered cubemaps (if not using atlas)

```javascript
// Using prefiltered cubemaps
scene.setSkybox([
    skyboxCubemap,
    prefiltered128,
    prefiltered64,
    prefiltered32,
    prefiltered16,
    prefiltered8,
    prefiltered4
]);

// Or using environment atlas
scene.setSkybox([skyboxCubemap, envAtlas]);
```

Sources: [src/scene/scene.js:872-895]()

### Skybox Properties

| Property | Type | Description |
|----------|------|-------------|
| `skyboxIntensity` | number | Multiplier for skybox brightness (non-physical) |
| `skyboxLuminance` | number | Luminance in lm/m² (physical units mode) |
| `skyboxMip` | number | Mip level to display (0-5, uses prefiltered cubemaps) |
| `skyboxRotation` | Quat | Rotation applied to skybox sampling |
| `skyboxHighlightMultiplier` | number | Multiplier after clipping to enhance bloom |

The skybox supports rotation via quaternion, which is converted to a 3×3 matrix for shader use. The rotation shader code is only included when rotation is non-identity to avoid overhead.

Sources: [src/scene/scene.js:648-770](), [src/scene/scene.js:712-726]()

### Prefiltered Cubemaps vs Environment Atlas

The engine supports two approaches for storing prefiltered environment data:

1. **Six Prefiltered Cubemaps**: Traditional approach with separate cubemaps for each roughness level (128×128, 64×64, 32×32, 16×16, 8×8, 4×4)

2. **Environment Atlas**: Single 2D texture containing all prefiltered data in an optimized layout, generated via `EnvLighting.generatePrefilteredAtlas()`

The atlas approach uses less memory and provides more efficient sampling. The `_internalEnvAtlas` is automatically generated and managed by the Scene when prefiltered cubemaps are provided.

Sources: [src/scene/scene.js:315-316](), [src/scene/scene.js:470-475](), [src/scene/scene.js:590-615]()

---

