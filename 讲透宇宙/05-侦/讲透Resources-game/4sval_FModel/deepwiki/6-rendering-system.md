<!-- source: DeepWiki mcp.deepwiki.com · repo 4sval/FModel · page 6 Rendering System · fetched 2026-11-16 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FModel/Resources/default.frag](FModel/Resources/default.frag)
- [FModel/Resources/default.vert](FModel/Resources/default.vert)
- [FModel/Resources/outline.vert](FModel/Resources/outline.vert)
- [FModel/Resources/picking.vert](FModel/Resources/picking.vert)
- [FModel/Views/Snooper/Buffers/BufferObject.cs](FModel/Views/Snooper/Buffers/BufferObject.cs)
- [FModel/Views/Snooper/Buffers/VertexArrayObject.cs](FModel/Views/Snooper/Buffers/VertexArrayObject.cs)
- [FModel/Views/Snooper/Options.cs](FModel/Views/Snooper/Options.cs)
- [FModel/Views/Snooper/Shading/Material.cs](FModel/Views/Snooper/Shading/Material.cs)
- [FModel/Views/Snooper/Shading/Shader.cs](FModel/Views/Snooper/Shading/Shader.cs)
- [FModel/Views/Snooper/Shading/Texture.cs](FModel/Views/Snooper/Shading/Texture.cs)
- [FModel/Views/Snooper/Shading/TextureHelper.cs](FModel/Views/Snooper/Shading/TextureHelper.cs)

</details>



This document provides an overview of FModel's OpenGL 4.6-based rendering system that powers the 3D Snooper viewer. The rendering system implements a physically-based rendering (PBR) pipeline with support for skeletal animation, multiple render passes, and game-specific texture channel remapping.

The rendering system is organized into four main subsystems:
- **[Shader System & Pipeline](#6.1)** - GLSL shader programs, rendering passes, and OpenGL pipeline management
- **[Material System](#6.2)** - Material parameter extraction, PBR properties, and material setup
- **[Texture System](#6.3)** - Texture loading, caching, channel swizzling, and game-specific fixes
- **[Lighting System](#6.4)** - Scene lights (point, spot), PBR lighting calculations, and light gizmos

For information about the higher-level 3D viewer interface and scene state management, see [3D Visualization (Snooper)](#5). For the camera system, see [Camera & Input](#5.6).

## Core Rendering Architecture

The rendering system centers around two primary classes: `Renderer` and `Options`. The `Renderer` class orchestrates the rendering pipeline, while the `Options` class [FModel/Views/Snooper/Options.cs:16-70]() manages scene state including models, textures, lights, and animations.

### Renderer and Options Architecture
```mermaid
graph TB
    subgraph "Snooper GameWindow"
        Snooper["Snooper<br/>OpenTK GameWindow"]
        OnRenderFrame["OnRenderFrame()"]
        OnUpdateFrame["OnUpdateFrame()"]
    end
    
    subgraph "Renderer Class"
        Renderer["Renderer.cs<br/>Main Rendering Engine"]
        RendererSetup["Setup()<br/>Initialize shaders, skybox, grid"]
        RendererRender["Render()<br/>Execute rendering passes"]
        RendererUpdate["Update()<br/>Animation, camera, input"]
        RendererLoad["Load()<br/>Load UObject exports"]
    end
    
    subgraph "Options Class"
        Options["Options.cs<br/>Scene State Manager"]
        ModelsDict["Models: Dictionary<FGuid, UModel>"]
        TexturesDict["Textures: Dictionary<FGuid, Texture>"]
        LightsList["Lights: List<Light>"]
        AnimationsList["Animations: List<Animation>"]
        IconsDict["Icons: Dictionary<string, Texture>"]
    end
    
    subgraph "Rendering Components"
        Skybox["Skybox<br/>Environment rendering"]
        Grid["Grid<br/>Reference plane"]
        ShaderDefault["_shader<br/>default.frag PBR"]
        ShaderOutline["_outline<br/>Selection highlight"]
        ShaderLight["_light<br/>Light gizmos"]
        ShaderBone["_bone<br/>Skeleton debug"]
        PickingTexture["PickingTexture<br/>Mouse picking FBO"]
    end
    
    Snooper --> OnRenderFrame
    Snooper --> OnUpdateFrame
    OnRenderFrame --> RendererRender
    OnUpdateFrame --> RendererUpdate
    
    Renderer --> Options
    Renderer --> Skybox
    Renderer --> Grid
    Renderer --> ShaderDefault
    Renderer --> ShaderOutline
    Renderer --> ShaderLight
    Renderer --> ShaderBone
    Renderer --> PickingTexture
    
    RendererSetup --> Options
    RendererRender --> Options
    RendererUpdate --> Options
    RendererLoad --> Options
    
    Options --> ModelsDict
    Options --> TexturesDict
    Options --> LightsList
    Options --> AnimationsList
    Options --> IconsDict
```

The `Renderer` class manages specialized shaders for different rendering passes, and delegates scene state management to the `Options` class. The rendering loop executes multiple passes: skybox, grid, main model pass, light pass, debug/outline pass, and picking pass.

**Sources:** [FModel/Views/Snooper/Options.cs:16-70](), [FModel/Views/Snooper/Shading/Shader.cs:10-25]()

## Rendering Pipeline Flow

The rendering system executes multiple passes per frame to achieve the final image. The `Renderer.Render()` method orchestrates the rendering sequence.

### Multi-Pass Rendering Pipeline
```mermaid
graph TD
    subgraph "Rendering Passes"
        RenderStart["Renderer.Render()"]
        ViewProjCalc["Calculate view and projection matrices"]
        
        SkyboxPass["Skybox Pass<br/>if ShowSkybox"]
        GridPass["Grid Pass<br/>if ShowGrid"]
        
        MainModelPass["Main Model Pass<br/>PBR Shader"]
        ModelLoop["Loop: Options.Models.Values"]
        ModelRender["model.Render(_shader, checker)"]
        
        LightPass["Light Pass<br/>Light Shader"]
        LightLoop["Loop: Options.Lights"]
        LightRender["light.Render(_light)"]
        
        OutlinePass["Outline/Debug Pass<br/>if model selected"]
        BonePass["Bone Pass<br/>if IsSkeletonTreeOpen"]
        
        PickingPass["Picking Pass<br/>Dedicated FBO"]
    end
    
    subgraph "Shader Programs"
        ShaderDefault["_shader<br/>default.vert/frag"]
        ShaderOutline["_outline<br/>outline.vert"]
        ShaderLight["_light<br/>light.vert/frag"]
        ShaderBone["_bone<br/>bone.vert/frag"]
        ShaderPicking["PickingTexture.Shader<br/>picking.vert/frag"]
    end
    
    RenderStart --> ViewProjCalc
    ViewProjCalc --> SkyboxPass
    SkyboxPass --> GridPass
    GridPass --> MainModelPass
    
    MainModelPass --> ModelLoop
    ModelLoop --> ModelRender
    ModelRender --> ShaderDefault
    
    ModelRender --> LightPass
    LightPass --> LightLoop
    LightLoop --> LightRender
    LightRender --> ShaderLight
    
    LightPass --> OutlinePass
    OutlinePass --> BonePass
    BonePass --> ShaderBone
    OutlinePass --> ShaderOutline
    
    OutlinePass --> PickingPass
    PickingPass --> ShaderPicking
```

Each rendering pass configures the appropriate shader and renders relevant scene objects. The main model pass uses the PBR shader with full lighting calculations, while the outline pass uses a specialized vertex shader [FModel/Resources/outline.vert:37-83]() for highlighting selected models.

**Sources:** [FModel/Resources/default.frag:219-270](), [FModel/Resources/outline.vert:1-83](), [FModel/Resources/picking.vert:1-63]()

## Scene State Management

The `Options` class serves as the central state manager for all scene data. It maintains dictionaries and lists for models, textures, lights, and animations, and provides methods for safe access and manipulation of scene objects.

### Options Class Responsibilities

| Method/Property | Purpose | Key Operations |
|-----------------|---------|----------------|
| `Models: Dictionary<FGuid, UModel>` | Model storage | Keyed by `FGuid` [FModel/Views/Snooper/Options.cs:23]() |
| `Textures: Dictionary<FGuid, Texture>` | Texture cache | Keyed by texture `LightingGuid` [FModel/Views/Snooper/Options.cs:24]() |
| `Lights: List<Light>` | Scene lights | Point lights and spot lights [FModel/Views/Snooper/Options.cs:25]() |
| `Animations: List<Animation>` | Active animations | Animation sequences and timers [FModel/Views/Snooper/Options.cs:28]() |
| `SetupModelsAndLights()` | Setup pass | Calls `Setup()` on all models and lights [FModel/Views/Snooper/Options.cs:72-85]() |
| `TryGetTexture(UTexture, bool, out Texture)` | Texture loading | Decode, cache, and apply `TextureHelper.FixChannels` [FModel/Views/Snooper/Options.cs:189-210]() |
| `SelectModel(FGuid)` | Selection change | Update selected model and reset section/morph [FModel/Views/Snooper/Options.cs:87-104]() |
| `RemoveModel(FGuid)` | Model deletion | Detach and remove attached models/props [FModel/Views/Snooper/Options.cs:111-119]() |

**Sources:** [FModel/Views/Snooper/Options.cs:16-210](), [FModel/Views/Snooper/Shading/TextureHelper.cs:12-72]()

## Model Rendering

Models are rendered using a combination of `BufferObject` and `VertexArrayObject` classes to manage GPU memory. The `VertexArrayObject` [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:7-22]() binds vertex and element buffers and defines the vertex attribute layout for the shaders.

### Rendering Components

| Component | Role | File Reference |
|-----------|------|----------------|
| `BufferObject<T>` | Wraps OpenGL VBO/EBO/SSBO handles | [FModel/Views/Snooper/Buffers/BufferObject.cs:6-83]() |
| `VertexArrayObject` | Manages VAO state and attribute pointers | [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:7-75]() |
| `Material` | Manages PBR parameters and texture binding | [FModel/Views/Snooper/Shading/Material.cs:17-59]() |
| `Shader` | Manages GLSL program lifecycle and uniforms | [FModel/Views/Snooper/Shading/Shader.cs:10-153]() |

The `Material.Setup()` method [FModel/Views/Snooper/Shading/Material.cs:73-159]() is responsible for extracting PBR parameters from `CMaterialParams2` and initializing the texture arrays for Diffuse, Normals, Specular, and Emissive channels.

**Sources:** [FModel/Views/Snooper/Buffers/BufferObject.cs:6-83](), [FModel/Views/Snooper/Shading/Material.cs:73-159](), [FModel/Views/Snooper/Buffers/VertexArrayObject.cs:24-37]()

## Animation and Dynamic Updates

The rendering system provides specialized support for skeletal animation through shader storage buffers (SSBOs) and vertex attribute processing. Bone transformations are computed on the GPU using matrices passed via `BufferObject` instances.

### Bone Matrix Processing

The vertex shader [FModel/Resources/default.vert:50-83]() computes final bone transformations by multiplying the current pose matrix with the inverse of the rest pose matrix.

```mermaid
graph TD
    subgraph "Bone Data Flow"
        BoneInfluences["vBoneInfluence + vBoneInfluenceExtra<br/>8 bones per vertex"]
        UnpackFunction["unpackBoneIDsAndWeights()<br/>Extract bone index and weight"]
        BoneSSBOs["Bone Matrix SSBOs<br/>binding = 1,2"]
        MatrixCalculation["boneMatrix * inverse(restMatrix)"]
        VertexBlending["Weighted vertex blending"]
    end
    
    subgraph "Shader Storage Buffers"
        FinalBones["uFinalBonesMatrix[]<br/>Current animation pose"]
        RestBones["uRestBonesMatrix[]<br/>Bind pose reference"]
    end
    
    subgraph "Vertex Transformation"
        BindPose["bindPos = mix(vPos, vMorphTargetPos, uMorphTime)"]
        BoneTransform["Apply bone transformations"]
        WorldTransform["Apply vInstanceMatrix"]
        ClipSpace["Apply uProjection * uView"]
    end
    
    BoneInfluences --> UnpackFunction
    UnpackFunction --> BoneSSBOs
    BoneSSBOs --> MatrixCalculation
    MatrixCalculation --> VertexBlending
    
    FinalBones --> MatrixCalculation
    RestBones --> MatrixCalculation
    
    BindPose --> BoneTransform
    BoneTransform --> WorldTransform
    WorldTransform --> ClipSpace
    VertexBlending --> BoneTransform
```

The system supports up to 8 bone influences per vertex by packing bone indices and weights into two `vec4` attributes [FModel/Resources/default.vert:9-10](), with efficient unpacking performed in the vertex shader [FModel/Resources/default.vert:45-48]().

**Sources:** [FModel/Resources/default.vert:50-83](), [FModel/Resources/outline.vert:25-28](), [FModel/Views/Snooper/Buffers/BufferObject.cs:67-72]()

---

