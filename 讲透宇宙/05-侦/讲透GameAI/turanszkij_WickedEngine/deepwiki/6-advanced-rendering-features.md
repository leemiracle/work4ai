<!-- source: DeepWiki mcp.deepwiki.com · repo turanszkij/WickedEngine · page 6 Advanced Rendering Features · fetched 2026-11-12 -->

# Advanced Rendering Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Editor/GraphicsWindow.cpp
- Editor/GraphicsWindow.h
- WickedEngine/offlineshadercompiler.cpp
- WickedEngine/shaders/Shaders_SOURCE.vcxitems
- WickedEngine/shaders/Shaders_SOURCE.vcxitems.filters
- WickedEngine/wiEnums.h
- WickedEngine/wiRenderPath3D.cpp
- WickedEngine/wiRenderPath3D.h
- WickedEngine/wiRenderPath3D_BindLua.cpp
- WickedEngine/wiRenderPath3D_BindLua.h
- WickedEngine/wiRenderer.cpp
- WickedEngine/wiRenderer.h
- WickedEngine/wiVersion.cpp

</details>



This page documents the advanced rendering techniques and features available in WickedEngine, including global illumination, post-processing effects, shadow systems, and screen-space techniques. These features extend beyond basic scene rendering to provide high-quality, physically-based visuals with support for both real-time rasterization and ray tracing paths.

For basic scene rendering and visibility culling, see [Rendering System](#3). For shader programming and material systems, see [Shader System](#4). For lighting fundamentals, see [Lighting and Shading](#4.4).

## Overview

WickedEngine provides a comprehensive suite of advanced rendering features that can be enabled and configured at runtime. These features are organized into several categories:

- **Global Illumination**: Multiple GI solutions including ray-traced surfel-based GI, probe-based DDGI, and voxel cone tracing VXGI (detailed in [Global Illumination](#5.1))
- **Post-Processing**: A full post-processing pipeline with temporal anti-aliasing, bloom, depth of field, motion blur, and upscaling (detailed in [Post-Processing Pipeline](#5.2))
- **Shadows**: Advanced shadow mapping with cascaded shadow maps, cube shadow maps, and ray-traced shadows (detailed in [Shadow System](#5.3))
- **Screen-Space Effects**: Various screen-space techniques including ambient occlusion, reflections, and global illumination (detailed in [Screen-Space Effects](#5.4))

## Architecture

### Advanced Rendering Pipeline Flow

```mermaid
flowchart TB
    subgraph "Scene Update"
        SCENE_UPDATE["Scene::Update()"]
        GI_RESOURCES["GI Resource Management<br/>SurfelGI/DDGI/VXGI"]
    end
    
    subgraph "Visibility & Prepass"
        VISIBILITY["UpdateVisibility()"]
        DEPTH_PREPASS["Depth Prepass"]
        PRIMITIVE_ID["PrimitiveID Buffer"]
    end
    
    subgraph "Advanced Lighting"
        TLAS["TLAS Update<br/>Raytracing Acceleration"]
        SURFEL_GI["SurfelGI_Coverage()<br/>SurfelGI()"]
        DDGI_UPDATE["DDGI()"]
        VXGI_VOXELIZE["VXGI_Voxelize()"]
        VXGI_RESOLVE["VXGI_Resolve()"]
    end
    
    subgraph "Shadow Passes"
        SHADOW_MAPS["DrawShadowmaps()"]
        RT_SHADOWS["Ray Traced Shadows<br/>Postprocess_RTShadow()"]
        SCREEN_SHADOWS["Screen Space Shadows"]
    end
    
    subgraph "Screen-Space Effects"
        SSAO["SSAO/HBAO/MSAO<br/>Postprocess_SSAO/HBAO/MSAO()"]
        RTAO["RTAO<br/>Postprocess_RTAO()"]
        SSR["SSR<br/>Postprocess_SSR()"]
        SSGI["SSGI<br/>Postprocess_SSGI()"]
        RT_DIFFUSE["RT Diffuse<br/>Postprocess_RTDiffuse()"]
        RT_REFLECTION["RT Reflection<br/>Postprocess_RTReflection()"]
    end
    
    subgraph "Main Rendering"
        OPAQUE_PASS["Opaque Pass<br/>DrawScene(DRAWSCENE_OPAQUE)"]
        TRANSPARENT_PASS["Transparent Pass<br/>DrawScene(DRAWSCENE_TRANSPARENT)"]
    end
    
    subgraph "Post-Processing"
        TAA["Temporal AA<br/>Postprocess_TemporalAA()"]
        BLOOM["Bloom<br/>ComputeBloom()"]
        DOF["Depth of Field"]
        MOTION_BLUR["Motion Blur"]
        TONEMAP["Tonemapping"]
        FSR2["FSR2 Upscaling"]
    end
    
    SCENE_UPDATE --> GI_RESOURCES
    GI_RESOURCES --> VISIBILITY
    VISIBILITY --> DEPTH_PREPASS
    DEPTH_PREPASS --> PRIMITIVE_ID
    DEPTH_PREPASS --> TLAS
    
    TLAS --> SURFEL_GI
    TLAS --> DDGI_UPDATE
    TLAS --> RT_SHADOWS
    TLAS --> RTAO
    TLAS --> RT_DIFFUSE
    TLAS --> RT_REFLECTION
    
    VISIBILITY --> SHADOW_MAPS
    SHADOW_MAPS --> RT_SHADOWS
    RT_SHADOWS --> SCREEN_SHADOWS
    
    PRIMITIVE_ID --> VXGI_VOXELIZE
    VXGI_VOXELIZE --> VXGI_RESOLVE
    
    DEPTH_PREPASS --> SSAO
    DEPTH_PREPASS --> RTAO
    DEPTH_PREPASS --> SSR
    DEPTH_PREPASS --> SSGI
    
    SURFEL_GI --> OPAQUE_PASS
    DDGI_UPDATE --> OPAQUE_PASS
    VXGI_RESOLVE --> OPAQUE_PASS
    SHADOW_MAPS --> OPAQUE_PASS
    SCREEN_SHADOWS --> OPAQUE_PASS
    SSAO --> OPAQUE_PASS
    RTAO --> OPAQUE_PASS
    SSR --> OPAQUE_PASS
    SSGI --> OPAQUE_PASS
    RT_DIFFUSE --> OPAQUE_PASS
    RT_REFLECTION --> OPAQUE_PASS
    
    OPAQUE_PASS --> TRANSPARENT_PASS
    TRANSPARENT_PASS --> TAA
    TAA --> BLOOM
    BLOOM --> DOF
    DOF --> MOTION_BLUR
    MOTION_BLUR --> TONEMAP
    TONEMAP --> FSR2
```

**Sources:** [WickedEngine/wiRenderPath3D.cpp:1-2500](), [WickedEngine/wiRenderer.h:1-1000]()

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Renderer Module"
        RENDERER_NS["wi::renderer namespace"]
        RENDER_FUNCS["Rendering Functions"]
        RESOURCE_CREATORS["Resource Creation"]
    end
    
    subgraph "Scene GI State"
        SCENE_SURFEL["Scene::surfelgi<br/>SurfelGI struct"]
        SCENE_DDGI["Scene::ddgi<br/>DDGI struct"]
        SCENE_VXGI["Scene::vxgi<br/>VXGI struct"]
    end
    
    subgraph "Resource Structures"
        SURFEL_RES["SurfelGIResources<br/>result_halfres, result"]
        RTAO_RES["RTAOResources<br/>normals, denoised, tiles"]
        SSR_RES["SSRResources<br/>texture_rayIndirectSpecular"]
        BLOOM_RES["BloomResources<br/>texture_bloom, texture_temp"]
        TAA_RES["TemporalAAResources<br/>history buffers"]
    end
    
    subgraph "RenderPath3D State"
        RP3D["RenderPath3D"]
        RP3D_RESOURCES["Resource Members<br/>surfelGIResources<br/>rtaoResources<br/>ssrResources<br/>etc."]
    end
    
    subgraph "Global State Control"
        RENDERER_FLAGS["Global Flags<br/>SURFELGI, DDGI_ENABLED<br/>VXGI_ENABLED<br/>raytracedShadows"]
        SETTERS["Setter Functions<br/>SetSurfelGIEnabled()<br/>SetDDGIEnabled()<br/>SetVXGIEnabled()"]
    end
    
    subgraph "Shader System"
        SHADING_HLSL["shadingHF.hlsli<br/>ForwardLighting()"]
        LIGHTING_HLSL["lightingHF.hlsli<br/>DirectionalLight()"]
        OBJECT_HLSL["objectHF.hlsli<br/>Material evaluation"]
    end
    
    RENDERER_NS --> RENDER_FUNCS
    RENDERER_NS --> RESOURCE_CREATORS
    
    RENDER_FUNCS --> SURFEL_RES
    RENDER_FUNCS --> RTAO_RES
    RENDER_FUNCS --> SSR_RES
    
    RP3D --> RP3D_RESOURCES
    RP3D_RESOURCES --> SURFEL_RES
    RP3D_RESOURCES --> RTAO_RES
    RP3D_RESOURCES --> SSR_RES
    RP3D_RESOURCES --> BLOOM_RES
    RP3D_RESOURCES --> TAA_RES
    
    SCENE_SURFEL -.updates.-> SURFEL_RES
    SCENE_DDGI -.updates.-> RENDER_FUNCS
    SCENE_VXGI -.updates.-> RENDER_FUNCS
    
    RENDERER_FLAGS --> SETTERS
    SETTERS -.controls.-> RENDER_FUNCS
    
    SHADING_HLSL --> LIGHTING_HLSL
    SHADING_HLSL --> OBJECT_HLSL
```

**Sources:** [WickedEngine/wiRenderer.h:420-750](), [WickedEngine/wiRenderPath3D.h:1-500](), [WickedEngine/wiScene.h:178-234]()

## Feature Control and Configuration

Advanced rendering features are controlled through a combination of global renderer settings, scene-level state, and per-frame resource management. The primary control mechanisms are:

### Global Enable/Disable Flags

The `wi::renderer` namespace provides global boolean flags and setter functions to enable or disable major features at runtime:

| Feature | Global Flag | Setter Function | Default |
|---------|-------------|-----------------|---------|
| Surfel GI | `SURFELGI` | `SetSurfelGIEnabled(bool)` | false |
| DDGI | `DDGI_ENABLED` | `SetDDGIEnabled(bool)` | false |
| VXGI | `VXGI_ENABLED` | `SetVXGIEnabled(bool)` | false |
| Ray Traced Shadows | `raytracedShadows` | `SetRaytracedShadowsEnabled(bool)` | false |
| Temporal AA | `temporalAA` | `SetTemporalAAEnabled(bool)` | false |
| Occlusion Culling | `occlusionCulling` | `SetOcclusionCullingEnabled(bool)` | true |
| Screen Space Shadows | `SCREENSPACESHADOWS` | N/A (set directly) | false |

**Sources:** [WickedEngine/wiRenderer.cpp:107-154](), [WickedEngine/wiRenderer.h:1-300]()

### Scene-Level State

The `Scene` class maintains persistent GPU resources for global illumination systems. These are allocated on first use when the corresponding feature is enabled:

- **`Scene::surfelgi`**: Buffers for surfel storage, alive/dead indices, grid cells, and ray data [WickedEngine/wiScene.h:178-193]()
- **`Scene::ddgi`**: Grid dimensions, probe buffer, depth texture, and ray allocation buffer [WickedEngine/wiScene.h:195-211]()
- **`Scene::vxgi`**: Voxel radiance textures, SDF, and clipmap management [WickedEngine/wiScene.h:213-234]()

These structures are updated during `Scene::Update()` and are created/destroyed based on the global enable flags [WickedEngine/wiScene.cpp:476-705]().

### RenderPath3D Resources

`RenderPath3D` manages per-frame rendering resources and intermediate render targets. Key resource structures include:

```cpp
// GI resources
SurfelGIResources surfelGIResources;

// Screen-space effect resources  
RTAOResources rtaoResources;
SSRResources ssrResources;
SSGIResources ssgiResources;
RTDiffuseResources rtdiffuseResources;
RTReflectionResources rtreflectionResources;

// Post-processing resources
TemporalAAResources temporalAAResources;
BloomResources bloomResources;
DepthOfFieldResources depthoffieldResources;
MotionBlurResources motionblurResources;
```

These are created via `Create*Resources()` functions during `ResizeBuffers()` and used throughout the rendering pipeline [WickedEngine/wiRenderPath3D.cpp:87-85]().

**Sources:** [WickedEngine/wiRenderPath3D.h:50-200](), [WickedEngine/wiRenderPath3D.cpp:87-300]()

## Acceleration Structures for Ray Tracing

Many advanced features leverage hardware ray tracing when available. The acceleration structure update is managed centrally:

```mermaid
flowchart LR
    subgraph "Scene Update"
        LIGHTMAP_REQ["Lightmap Requests"]
        ACCEL_FLAG["acceleration_structure_update_requested"]
    end
    
    subgraph "Acceleration Structure"
        TLAS["Scene::TLAS<br/>RaytracingAccelerationStructure"]
        TLAS_INST["TLAS_instancesUpload[]<br/>Instance Buffer"]
        BVH["Scene::BVH<br/>Software BVH fallback"]
    end
    
    subgraph "Update Path"
        UPDATE_TLAS["UpdateRaytracingAccelerationStructures()"]
        HW_PATH["Hardware TLAS Build"]
        SW_PATH["Software BVH::Update()"]
    end
    
    LIGHTMAP_REQ --> ACCEL_FLAG
    ACCEL_FLAG --> UPDATE_TLAS
    
    UPDATE_TLAS --> HW_PATH
    UPDATE_TLAS --> SW_PATH
    
    HW_PATH --> TLAS
    HW_PATH --> TLAS_INST
    SW_PATH --> BVH
```

The `Scene` maintains both hardware (`TLAS`) and software (`BVH`) acceleration structures. The TLAS is rebuilt when `IsAccelerationStructureUpdateRequested()` returns true, which occurs when:
- Lightmap rendering is requested
- Objects are added/removed from the scene
- Explicitly requested via `SetAccelerationStructureUpdateRequested(true)`

The TLAS instance buffer is populated during `Scene::Update()` and consumed by `UpdateRaytracingAccelerationStructures()` [WickedEngine/wiRenderer.cpp:15000-15500]().

**Sources:** [WickedEngine/wiScene.h:83-89](), [WickedEngine/wiScene.cpp:271-292](), [WickedEngine/wiScene.cpp:431-459]()

## Integration with Main Rendering

Advanced rendering features integrate into the main `RenderPath3D::Render()` pipeline at specific points:

### Pre-Opaque Pass

Before the main opaque rendering pass, several compute-based effects run:

1. **Shadow map generation** via `DrawShadowmaps()` for traditional shadow mapping
2. **Acceleration structure update** via `UpdateRaytracingAccelerationStructures()` 
3. **GI updates**:
   - `SurfelGI_Coverage()` and `SurfelGI()` for surfel-based GI
   - `DDGI()` for probe-based GI
   - `VXGI_Voxelize()` for voxel GI (in separate pass)
4. **Screen-space effects**:
   - Ambient occlusion (`Postprocess_SSAO/HBAO/MSAO/RTAO()`)
   - Screen-space reflections (`Postprocess_SSR()`)
   - Screen-space GI (`Postprocess_SSGI()`)

These effects write to intermediate textures that are sampled during the main lighting pass [WickedEngine/wiRenderPath3D.cpp:500-1500]().

### Shader Integration

The object pixel shader (`objectHF.hlsli`) and shading helpers (`shadingHF.hlsli`) sample the results of advanced rendering features during `ForwardLighting()`:

- **GI contribution**: Reads from surfel GI texture, DDGI probes, or VXGI voxels
- **Shadow contribution**: Samples shadow maps or ray-traced shadow results
- **AO contribution**: Multiplies ambient occlusion from SSAO/RTAO
- **Reflection contribution**: Adds screen-space or ray-traced reflections

[WickedEngine/shaders/shadingHF.hlsli:1-800](), [WickedEngine/shaders/lightingHF.hlsli:1-700]()

### Post-Transparent Pass

After transparent rendering, the post-processing chain applies temporal and screen-space effects in sequence:

1. **Temporal Anti-Aliasing** accumulates history to reduce aliasing
2. **Bloom** extracts and blurs bright regions
3. **Depth of Field** applies bokeh blur based on depth
4. **Motion Blur** applies directional blur based on velocity
5. **Tonemapping** maps HDR to display range
6. **Upscaling** (FSR/FSR2) renders at lower resolution and upscales
7. **Final AA** (FXAA) as a fast anti-aliasing pass

Each effect reads from the previous effect's output and writes to the next [WickedEngine/wiRenderPath3D.cpp:2000-4000]().

**Sources:** [WickedEngine/wiRenderPath3D.cpp:500-4500](), [WickedEngine/shaders/objectHF.hlsli:1-800]()

## Resource Lifetime and Management

Advanced rendering resources follow specific lifetime patterns to minimize allocation overhead:

### Persistent Scene Resources

GI resources in the `Scene` are allocated once when enabled and persist until disabled or the scene is destroyed. These include large GPU buffers that would be expensive to recreate each frame:

- **SurfelGI**: ~50MB+ for surfel, data, variance, and grid buffers [WickedEngine/wiScene.cpp:477-560]()
- **DDGI**: Dependent on grid resolution, typically 10-100MB for probe and ray data [WickedEngine/wiScene.cpp:568-629]()
- **VXGI**: 3D texture arrays based on voxel resolution [WickedEngine/wiScene.cpp:652-705]()

### Per-Frame RenderPath Resources

`RenderPath3D` resources are created during `ResizeBuffers()` and maintained for the lifetime of the render path. These include intermediate render targets and history buffers:

- **Temporal AA**: History buffers at full resolution
- **Screen-space effects**: Half or quarter-resolution intermediate buffers
- **Post-processing**: Temporary buffers for blur, downsample chains

Resources use GPU memory aliasing where possible to reduce total VRAM usage [WickedEngine/wiRenderPath3D.cpp:122-300]().

### Conditional Creation

Resources are only created when the corresponding feature is enabled, checked via functions like:
- `wi::renderer::GetSurfelGIEnabled()`
- `wi::renderer::GetDDGIEnabled()`
- `wi::renderer::GetVXGIEnabled()`

This conditional creation is evaluated in `RenderPath3D::ResizeBuffers()` [WickedEngine/wiRenderPath3D.cpp:87-500]().

**Sources:** [WickedEngine/wiRenderPath3D.cpp:87-500](), [WickedEngine/wiScene.cpp:476-705]()

## Performance Considerations

### Render Resolution vs. Effect Resolution

Many advanced effects render at reduced resolution for performance:

| Effect | Typical Resolution | Upsampling Method |
|--------|-------------------|-------------------|
| Surfel GI | 50% (halfres) | Bilateral upsampling |
| SSAO/HBAO/MSAO | 100% | Direct |
| RTAO | 50% with denoising | Bilateral upsampling |
| SSR | 50-100% | Temporal accumulation |
| SSGI | 25% (quarterres) | Bilateral upsampling |
| RT Diffuse | 50% | Spatial-temporal denoise |
| RT Reflection | 50% | Spatial-temporal denoise |
| Volumetric Clouds | 25-50% | Custom upsampling |

Lower resolution effects use bilateral upsampling (`Postprocess_Upsample_Bilateral()`) to preserve edges during upscale [WickedEngine/wiRenderer.cpp:10000-11000]().

### Compute Shader Optimization

Advanced effects are implemented as compute shaders for efficiency:
- Tile-based processing reduces memory bandwidth
- Shared memory for local data reuse
- Wave intrinsics for cross-thread communication
- Async compute for overlapping with graphics work

The compute shaders are organized in [WickedEngine/shaders/]() with names matching the feature (e.g., `rtaoCS.hlsl`, `ssrCS.hlsl`).

### Quality Settings

Most effects expose quality parameters that can be tuned:
- Ray count for ray-traced effects
- Sample count for screen-space effects
- Blur radius for post-processing
- Temporal accumulation factor

These are configurable per-feature through the respective resource structures or directly via renderer API [WickedEngine/wiRenderer.h:400-800]().

**Sources:** [WickedEngine/wiRenderPath3D.cpp:500-4500](), [WickedEngine/wiRenderer.h:400-800]()

## Debug Visualization

Advanced rendering features provide debug visualization modes for development and tuning:

```cpp
// Enable debug visualizations
wi::renderer::SetDebugPartitionTreeEnabled(bool);  // BVH debug
wi::renderer::SetDDGIDebugEnabled(bool);           // DDGI probe visualization
wi::renderer::SetVXGIDebugEnabled(bool);           // VXGI voxel visualization
wi::renderer::SetDebugLightCullingEnabled(bool);   // Tile light counts
```

Debug rendering is performed in `DrawDebugWorld()` which visualizes:
- BVH/acceleration structure hierarchy
- DDGI probe positions and data
- VXGI voxel grids and clipmaps
- Light culling tile heatmaps

Debug textures can be output via `debugUAV` in `RenderPath3D` for per-pixel inspection [WickedEngine/wiRenderPath3D.cpp:1000-2000]().

**Sources:** [WickedEngine/wiRenderer.cpp:100-200](), [WickedEngine/wiRenderPath3D.cpp:1000-2000]()

## Scripting Interface

Advanced rendering features are exposed to Lua scripting for runtime control:

```lua
-- Enable/disable features
renderer.SetSurfelGIEnabled(true)
renderer.SetDDGIEnabled(true)
renderer.SetVXGIEnabled(false)
renderer.SetRaytracedShadowsEnabled(true)
renderer.SetTemporalAAEnabled(true)

-- Configure DDGI
local scene = GetScene()
scene.DDGI_SetGridDimensions(32, 8, 32)
scene.DDGI_SetSmoothBackface(0.01)

-- Check for ray tracing support
if renderer.IsRaytracingSupported() then
    renderer.SetRaytracedShadowsEnabled(true)
end
```

The scripting bindings are defined in the `wi::renderer` namespace bindings [WickedEngine/wiScene_BindLua.cpp:1-10000](), [Content/Documentation/ScriptingAPI-Documentation.md:145-196]().

**Sources:** [Content/Documentation/ScriptingAPI-Documentation.md:145-196](), [WickedEngine/wiScene_BindLua.cpp:1-5000]()

---

For detailed information on specific advanced rendering features:
- Global illumination techniques and implementation: [Global Illumination](#5.1)
- Post-processing pipeline and effects: [Post-Processing Pipeline](#5.2)
- Shadow mapping and ray-traced shadows: [Shadow System](#5.3)
- Screen-space effect implementations: [Screen-Space Effects](#5.4)

---

