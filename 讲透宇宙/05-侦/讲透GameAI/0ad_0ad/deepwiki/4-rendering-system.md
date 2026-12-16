<!-- source: DeepWiki mcp.deepwiki.com · repo 0ad/0ad · page 4 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- binaries/data/mods/public/gui/session/diplomacy/DiplomacyDialog.js
- binaries/data/mods/public/gui/session/diplomacy/DiplomacyDialogColorsButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMap.js
- binaries/data/mods/public/gui/session/minimap/MiniMap.xml
- binaries/data/mods/public/gui/session/minimap/MiniMapDiplomacyColorsButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMapFlareButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMapIdleWorkerButton.js
- binaries/data/mods/public/gui/session/minimap/MiniMapPanel.js
- source/graphics/GameView.cpp
- source/graphics/GameView.h
- source/graphics/LOSTexture.cpp
- source/graphics/LOSTexture.h
- source/graphics/MiniMapTexture.cpp
- source/graphics/MiniMapTexture.h
- source/graphics/Overlay.cpp
- source/graphics/TerritoryTexture.cpp
- source/graphics/TerritoryTexture.h
- source/gui/ObjectTypes/CChart.cpp
- source/gui/ObjectTypes/CChart.h
- source/gui/ObjectTypes/CMiniMap.cpp
- source/gui/ObjectTypes/CMiniMap.h
- source/ps/CStrInternStatic.h
- source/renderer/DebugRenderer.cpp
- source/renderer/DebugRenderer.h
- source/renderer/DecalRData.cpp
- source/renderer/DecalRData.h
- source/renderer/HWLightingModelRenderer.cpp
- source/renderer/HWLightingModelRenderer.h
- source/renderer/InstancingModelRenderer.cpp
- source/renderer/InstancingModelRenderer.h
- source/renderer/ModelRenderer.cpp
- source/renderer/ModelRenderer.h
- source/renderer/ModelVertexRenderer.h
- source/renderer/OverlayRenderer.cpp
- source/renderer/OverlayRenderer.h
- source/renderer/PatchRData.cpp
- source/renderer/PatchRData.h
- source/renderer/PostprocManager.cpp
- source/renderer/PostprocManager.h
- source/renderer/RenderModifiers.cpp
- source/renderer/RenderModifiers.h
- source/renderer/Renderer.cpp
- source/renderer/Renderer.h
- source/renderer/RenderingOptions.cpp
- source/renderer/RenderingOptions.h
- source/renderer/SceneRenderer.cpp
- source/renderer/ShadowMap.cpp
- source/renderer/ShadowMap.h
- source/renderer/SilhouetteRenderer.cpp
- source/renderer/SilhouetteRenderer.h
- source/renderer/SkyManager.cpp
- source/renderer/SkyManager.h
- source/renderer/TerrainOverlay.cpp
- source/renderer/TerrainOverlay.h
- source/renderer/TerrainRenderer.cpp
- source/renderer/TerrainRenderer.h
- source/renderer/TexturedLineRData.cpp
- source/renderer/TexturedLineRData.h
- source/renderer/VertexArray.cpp
- source/renderer/VertexArray.h
- source/renderer/VertexBuffer.cpp
- source/renderer/VertexBuffer.h
- source/renderer/VertexBufferManager.cpp
- source/renderer/VertexBufferManager.h
- source/renderer/WaterManager.cpp
- source/renderer/WaterManager.h
- source/renderer/backend/IDeviceCommandContext.h
- source/renderer/backend/dummy/DeviceCommandContext.cpp
- source/renderer/backend/dummy/DeviceCommandContext.h
- source/renderer/backend/gl/DeviceCommandContext.cpp
- source/renderer/backend/gl/DeviceCommandContext.h
- source/renderer/scripting/JSInterface_Renderer.cpp
- source/renderer/scripting/JSInterface_Renderer.h
- source/tools/atlas/GameInterface/Brushes.cpp
- source/tools/atlas/GameInterface/Brushes.h

</details>



The Rendering System in 0 A.D. is responsible for transforming the game's 3D world and entities into visual output on the screen. This document provides an overview of the rendering architecture, major components, and rendering pipeline. For details about specific rendering features like water effects or shadows, see their respective dedicated pages.

## System Architecture

The rendering system is built on a multi-layered architecture that abstracts hardware-specific rendering details while providing high-performance rendering capabilities.

```mermaid
graph TD
    subgraph "Game Core"
        CGame["CGame"]
        CSimulation2["CSimulation2"]
        CGameView["CGameView"]
    end

    subgraph "Core Renderer Components"
        CRenderer["CRenderer"]
        ShaderManager["CShaderManager"]
        TextureManager["CTextureManager"]
        VertexBufferManager["CVertexBufferManager"]
        TimeManager["CTimeManager"]
        FontManager["CFontManager"]
        DebugRenderer["CDebugRenderer"]
    end

    subgraph "Scene Rendering"
        SceneRenderer["CSceneRenderer"]
        TerrainRenderer["TerrainRenderer"]
        WaterManager["WaterManager"]
        ModelRenderer["ModelRenderer"]
        SkyManager["SkyManager"]
        OverlayRenderer["OverlayRenderer"]
        PostprocManager["CPostprocManager"]
        ShadowMap["ShadowMap"]
    end

    subgraph "Render Data"
        PatchRData["CPatchRData"]
        DecalRData["CDecalRData"]
        ModelRData["CModelRData"]
    end

    subgraph "Backend Abstraction"
        IDevice["Renderer::Backend::IDevice"]
        IDeviceCommandContext["Renderer::Backend::IDeviceCommandContext"]
        IBuffer["Renderer::Backend::IBuffer"]
        ITexture["Renderer::Backend::ITexture"]
        IFramebuffer["Renderer::Backend::IFramebuffer"]
        IShaderProgram["Renderer::Backend::IShaderProgram"]
    end

    CGame --> CGameView
    CGame --> CSimulation2
    CGameView --> SceneRenderer
    
    CRenderer --> SceneRenderer
    CRenderer --> ShaderManager
    CRenderer --> TextureManager
    CRenderer --> VertexBufferManager
    CRenderer --> TimeManager
    CRenderer --> PostprocManager
    CRenderer --> FontManager
    CRenderer --> DebugRenderer
    
    SceneRenderer --> TerrainRenderer
    SceneRenderer --> WaterManager
    SceneRenderer --> ModelRenderer
    SceneRenderer --> SkyManager
    SceneRenderer --> OverlayRenderer
    SceneRenderer --> ShadowMap
    
    TerrainRenderer --> PatchRData
    TerrainRenderer --> DecalRData
    ModelRenderer --> ModelRData
    
    CRenderer --> IDevice
    CRenderer --> IDeviceCommandContext
    ShaderManager --> IShaderProgram
    TextureManager --> ITexture
    VertexBufferManager --> IBuffer
    PostprocManager --> IFramebuffer
```

Sources:
- [source/renderer/Renderer.cpp:1-318]()
- [source/renderer/Renderer.h:1-58]()
- [source/graphics/GameView.cpp:1-165]()

## Core Components

### CRenderer

The `CRenderer` class is the main entry point for the rendering system. It initializes all rendering resources, coordinates the frame rendering process, and manages rendering-related subsystems.

Key responsibilities include:
- Managing the render target (window or framebuffer)
- Initializing and coordinating subsystems (ShaderManager, TextureManager, etc.)
- Executing the rendering pipeline for each frame
- Handling screen resizing and renderer state changes
- Collecting rendering statistics

```cpp
// Performs a frame render
void CRenderer::RenderFrame(const bool needsPresent);

// Signal frame start and end
void CRenderer::BeginFrame();
void CRenderer::EndFrame();

// Resize renderer view
void CRenderer::Resize(int width, int height);

// Reload shaders when settings change
void CRenderer::ReloadShaders();
```

Sources:
- [source/renderer/Renderer.cpp:432-448]()
- [source/renderer/Renderer.cpp:824-849]()
- [source/renderer/Renderer.cpp:382-391]()

### SceneRenderer

The `CSceneRenderer` is responsible for rendering the 3D game world, managing:
- View frustum and camera setup
- Scene culling (determining which objects are visible)
- Coordinating the rendering stages (terrain, water, models, etc.)
- Handling different render modes (normal, wireframe, etc.)

Sources:
- [source/renderer/SceneRenderer.cpp:1-50]()

### Rendering Subsystems

| Subsystem | Description |
|-----------|-------------|
| TerrainRenderer | Renders terrain patches, blends, and terrain-related elements |
| WaterManager | Manages water rendering, reflections, refractions, and water effects |
| ModelRenderer | Renders 3D models with support for instancing and animations |
| SkyManager | Handles sky rendering and sky textures |
| OverlayRenderer | Renders 2D overlay elements on the 3D scene |
| ShadowMap | Manages shadow rendering including cascaded shadow maps |
| PostprocManager | Handles post-processing effects like bloom and color correction |

Sources:
- [source/renderer/TerrainRenderer.cpp:102-115]()
- [source/renderer/WaterManager.cpp:71-105]()
- [source/renderer/ModelRenderer.cpp:47-67]()
- [source/renderer/SkyManager.cpp:42-47]()
- [source/renderer/OverlayRenderer.cpp:213-236]()
- [source/renderer/ShadowMap.cpp:187-217]()
- [source/renderer/PostprocManager.cpp:84-89]()

## Rendering Pipeline

The rendering pipeline transforms the game state into a rendered frame through multiple stages:

```mermaid
flowchart TD
    RenderFrame["RenderFrame()"] --> AcquireBackbuffer["Acquire Backbuffer"]
    AcquireBackbuffer --> BeginFrame["BeginFrame()"]
    BeginFrame --> PrepareScene["PrepareScene()"]
    PrepareScene --> RenderShadows["Render Shadow Maps"]
    
    RenderShadows --> WaterPrepass["Water Reflection/Refraction"]
    WaterPrepass --> FancyEffects["Fancy Water Effects"]
    
    FancyEffects --> MainPass["Main Rendering Pass"]
    MainPass --> RenderTerrain["Render Terrain"]
    RenderTerrain --> RenderWater["Render Water"]
    RenderWater --> RenderModels["Render Models"]
    RenderModels --> RenderSky["Render Sky"]
    RenderSky --> RenderOverlays["Render Overlays"]
    
    RenderOverlays --> Postprocessing["Apply Post-processing"]
    
    Postprocessing --> RenderUI["Render 2D UI"]
    RenderUI --> RenderDebug["Render Debug Overlays"]
    RenderDebug --> EndFrame["EndFrame()"]
    EndFrame --> Present["Present"]
```

Sources:
- [source/renderer/Renderer.cpp:470-607]()

### Frame Rendering Process

1. **Begin Frame**: Initialize per-frame data, reset statistics
   ```cpp
   void CRenderer::BeginFrame() {
       // Reset per-frame stats
       m_Stats.Reset();
       // Reload shaders if needed
       if (m_ShadersDirty)
           ReloadShaders();
       // Begin frame for scene renderer
       m_sceneRenderer.BeginFrame();
   }
   ```

2. **Scene Preparation**: Determine visible objects, update camera
   ```cpp
   void CGameView::Prepare(Renderer::Backend::IDeviceCommandContext* deviceCommandContext) {
       g_Renderer.GetSceneRenderer().PrepareScene(deviceCommandContext, *this);
   }
   ```

3. **Shadow Pass**: Render shadow maps for lighting
   - Multiple cascades for different distances
   - Shadow casting objects are rendered from light's perspective

4. **Water Pre-pass**: For advanced water effects
   - Render reflection pass (scene from below water level, flipped)
   - Render refraction pass (underwater parts)
   - Generate water-related effects (waves, foam)

5. **Main Rendering Pass**:
   - Render terrain (patches, blends, decals)
   - Render models (batched by material)
   - Render water surfaces
   - Render sky and atmosphere
   - Render overlays and particles

6. **Post-processing**: Apply screen-space effects
   - HDR bloom
   - Color correction
   - Anti-aliasing

7. **UI Rendering**: Render 2D interface elements
   - HUD elements
   - Text
   - Console and debug displays

8. **End Frame**: Finalize rendering and present to screen

Sources:
- [source/renderer/Renderer.cpp:824-848]()
- [source/graphics/GameView.cpp:236-252]()
- [source/renderer/PostprocManager.cpp:655-702]()

## Terrain Rendering

The terrain renderer manages the visualization of landscape using a patch-based system:

```mermaid
graph TD
    subgraph "Terrain Components"
        CTerrain["CTerrain"]
        CPatch["CPatch"]
        CMiniPatch["CMiniPatch"]
        TerrainRenderer["TerrainRenderer"]
        CPatchRData["CPatchRData"]
    end

    subgraph "Terrain Texturing"
        TerrainTextureManager["TerrainTextureManager"]
        TerrainTextureEntry["CTerrainTextureEntry"]
        BlendSplat["Blend Splat"]
    end

    CTerrain --> CPatch
    CPatch --> CMiniPatch
    CPatch --> CPatchRData
    TerrainRenderer --> CPatchRData
    TerrainRenderer --> BlendSplat
    CMiniPatch --> TerrainTextureEntry
    TerrainTextureManager --> TerrainTextureEntry
    TerrainTextureEntry --> BlendSplat
```

Key features:
- Patch-based terrain system for efficient rendering
- Multi-texturing with blending between terrain types
- Support for decals (markings on terrain)
- Normal mapping for detailed lighting
- Level-of-detail management

Sources:
- [source/renderer/TerrainRenderer.cpp:148-164]()
- [source/renderer/TerrainRenderer.cpp:246-326]()
- [source/renderer/PatchRData.cpp:206-213]()
- [source/renderer/PatchRData.cpp:272-439]()

## Water Rendering

Water rendering supports different quality levels from simple to advanced:

| Feature | Simple Water | Fancy Water |
|---------|--------------|------------|
| Animation | Basic texture animation | Complex wave simulation |
| Reflections | No | Yes, with real-time rendering |
| Refractions | No | Yes, with distortion effects |
| Shore Effects | No | Foam, waves, spray |
| Normal Mapping | No | Yes, for realistic lighting |

Sources:
- [source/renderer/WaterManager.cpp:657-722]()
- [source/renderer/TerrainRenderer.cpp:439-655]()

## Model Rendering

The model renderer manages the visualization of all 3D objects in the game, supporting multiple rendering techniques:

1. **Hardware Lighting**: Basic rendering for low-end hardware
2. **Shader-based**: Using programmable shader pipelines
3. **Instancing**: Efficient batching of identical models

Key features:
- Skinned model animation support
- Material system with diffuse, normal, and specular maps
- Batching and sorting for performance
- Level-of-detail support
- Shadow casting and receiving

Sources:
- [source/renderer/ModelRenderer.cpp:47-172]()
- [source/renderer/InstancingModelRenderer.cpp:1-50]()

## Shadow System

The shadow system provides realistic shadows using cascaded shadow mapping:

```mermaid
graph TD
    subgraph "Shadow Components"
        ShadowMap["ShadowMap"]
        LightTransform["Light Transform"]
        ShadowCasterBound["Shadow Caster Bound"]
        ShadowReceiverBound["Shadow Receiver Bound"]
    end

    subgraph "Cascades"
        Cascade1["Near Cascade"]
        Cascade2["Mid Cascade"]
        Cascade3["Far Cascade"]
        Cascade4["Distant Cascade"]
    end

    ShadowMap --> LightTransform
    ShadowMap --> ShadowCasterBound
    ShadowMap --> ShadowReceiverBound
    ShadowMap --> Cascade1
    ShadowMap --> Cascade2
    ShadowMap --> Cascade3
    ShadowMap --> Cascade4
```

Key features:
- Multiple shadow cascades for different distance ranges
- Shadow filtering for soft shadows
- Efficient culling of shadow casters
- Dynamic shadow resolution based on distance

Sources:
- [source/renderer/ShadowMap.cpp:187-217]()
- [source/renderer/ShadowMap.cpp:313-337]()

## Post-processing

The post-processing system applies screen-space effects to enhance visual quality:

```mermaid
flowchart TD
    RenderScene["Scene Rendering"] --> CaptureFramebuffer["Capture Scene to Framebuffer"]
    CaptureFramebuffer --> HDR["HDR Processing"]
    HDR --> Bloom["Bloom Effect"]
    Bloom --> Blur["Gaussian Blur"]
    Blur --> ColorCorrection["Color Correction"]
    ColorCorrection --> Sharpening["Sharpening"]
    Sharpening --> FXAA["FXAA Anti-aliasing"]
    FXAA --> FinalComposite["Final Composite"]
    FinalComposite --> BackBuffer["Output to Backbuffer"]
```

Sources:
- [source/renderer/PostprocManager.cpp:615-664]()
- [source/renderer/PostprocManager.cpp:655-702]()

## Special Rendering Systems

### Line of Sight (Fog of War)

The LOS system visualizes explored vs. unexplored territory:
- Dynamic texture generation based on visibility data
- Smooth transitions between visibility states
- Efficient updates only when visibility changes

Sources:
- [source/graphics/LOSTexture.cpp:129-255]()

### Mini-map

The mini-map system provides a top-down overview of the game world:
- Real-time texture updates
- Entity icons and territory visualization
- Customizable appearance and rendering modes

Sources:
- [source/graphics/MiniMapTexture.cpp:286-351]()
- [source/gui/ObjectTypes/CMiniMap.cpp:271-333]()

## Rendering Backend

The rendering system uses an abstraction layer to support multiple graphics APIs:

```mermaid
graph TD
    subgraph "Backend Interface"
        IDevice["IDevice"]
        IDeviceCommandContext["IDeviceCommandContext"]
        IBuffer["IBuffer"]
        ITexture["ITexture"]
        IFramebuffer["IFramebuffer"]
        IShaderProgram["IShaderProgram"]
    end

    subgraph "Backend Implementations"
        GL["OpenGL Backend"]
        Vulkan["Vulkan Backend"]
    end

    IDevice --> GL
    IDevice --> Vulkan
    IDeviceCommandContext --> GL
    IDeviceCommandContext --> Vulkan
```

Key features:
- Abstract interface for graphics operations
- Multiple backend implementations (OpenGL, Vulkan)
- Resource management (buffers, textures, framebuffers)
- Command recording and submission
- State management and validation

Sources:
- [source/renderer/backend/gl/DeviceCommandContext.cpp:1-50]()
- [source/renderer/Renderer.cpp:138-149]()

## Debug and Profiling

The rendering system includes tools for debugging and performance analysis:

- **DebugRenderer**: Visualizes physics, pathfinding, and selection
- **Performance Statistics**: Frame times, draw calls, polygon counts
- **Wireframe Mode**: Visualizes mesh structure
- **Screenshot Functionality**: Supports high-resolution captures

Sources:
- [source/renderer/DebugRenderer.cpp:1-50]()
- [source/renderer/Renderer.cpp:649-823]()

## Conclusion

The 0 A.D. rendering system provides a flexible and powerful framework for visualizing the game world. Its modular design with clear separation of responsibilities allows for ongoing improvements and optimizations while maintaining support for a wide range of hardware capabilities.

---

