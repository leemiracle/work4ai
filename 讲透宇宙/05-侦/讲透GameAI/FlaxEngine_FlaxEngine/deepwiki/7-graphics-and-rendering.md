<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 7 Graphics and Rendering · fetched 2026-11-12 -->

# Graphics and Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Editor/Surface/ParticleEmitterSurface.cs
- Source/Editor/Surface/VisjectSurface.DragDrop.cs
- Source/Engine/Particles/Graph/GPU/GPUParticles.cpp
- Source/Engine/Particles/Graph/GPU/GPUParticles.h
- Source/Engine/Particles/ParticleEffect.cpp
- Source/Engine/Particles/ParticleEffect.h
- Source/Engine/Particles/Particles.cpp
- Source/Engine/Particles/Particles.h
- Source/Engine/Renderer/RenderList.cpp
- Source/Engine/Renderer/RenderList.h
- Source/Engine/Renderer/Renderer.cpp
- Source/Engine/UI/SpriteRender.cpp
- Source/Engine/UI/SpriteRender.h
- Source/Engine/UI/TextRender.h

</details>



## Purpose and Scope

This document provides a high-level overview of the graphics and rendering architecture in Flax Engine. The rendering subsystem orchestrates scene rendering from draw call collection through final frame composition, coordinating multiple subsystems including the rendering pipeline, GPU device abstraction, material system, global illumination, models, and 2D/UI rendering.

For detailed technical implementations, see the child pages:
- **[Rendering System Overview](#7.1)** — RenderList, Renderer, SceneRendering, RenderTask/RenderView, draw call collection, GBuffer pass, shadows, post-processing, occlusion culling, foliage rendering.
- **[Global Illumination System](#7.2)** — DDGI probe system, Global SDF, Global Surface Atlas, and ray tracing integration shaders and passes.
- **[GPU Device and Graphics API Backends](#7.3)** — GPUDevice abstraction, GPUContext command recording, DX11/DX12/Vulkan/WebGPU backends, pipeline state, shaders compilation, textures, buffers.
- **[Material System](#7.4)** — Material asset pipeline: MaterialShader, MaterialParams, MaterialInstance, forward/deferred/terrain shaders, HLSL templates, MaterialGenerator.
- **[2D Rendering and UI Rendering](#7.5)** — Render2D system for 2D drawing (fonts, sprites, GUI), FontAsset/Font pipeline, GUI shader, splash screen rendering.
- **[Models, Meshes and Mesh Tooling](#7.6)** — Model/SkinnedModel assets, Mesh/MeshBase/MeshAccessor, LODs, collision proxies, mesh acceleration structures, and the ModelTool import pipeline (OpenFBX/Assimp).

Sources: [Source/Engine/Renderer/Renderer.cpp:78-107](), [Source/Engine/Renderer/RenderList.h:199-232]()

## Architecture Overview

The rendering architecture follows a multi-phase approach where scene data is collected, organized, and rendered through specialized passes managed by `RendererService` and `Renderer` classes [Source/Engine/Renderer/Renderer.cpp:59-108]().

### High-Level Rendering Pipeline

```mermaid
graph TB
    subgraph "Scene & Task"
        Level["Level<br/>Scene actors"]
        SceneRendering["SceneRendering<br/>Per-scene draw lists"]
        RenderTask["RenderTask<br/>Frame orchestration"]
    end
    
    subgraph "Core Renderer"
        Renderer["Renderer::Render<br/>Main render function"]
        RenderList["RenderList<br/>Draw call storage"]
        RenderContext["RenderContext<br/>View and scene state"]
    end
    
    subgraph "Rendering Passes"
        GBufferPass["GBufferPass<br/>Deferred geometry"]
        LightPass["LightPass<br/>Lighting"]
        ForwardPass["ForwardPass<br/>Transparency"]
        PostFxPass["PostProcessingPass<br/>Effects"]
    end
    
    subgraph "Global Illumination"
        GlobalSDF["GlobalSignDistanceFieldPass"]
        SurfaceAtlas["GlobalSurfaceAtlasPass"]
        DDGI["DynamicDiffuseGlobalIlluminationPass"]
    end
    
    Level --> SceneRendering
    SceneRendering --> RenderTask
    RenderTask --> Renderer
    Renderer --> RenderContext
    Renderer --> RenderList
    
    Renderer --> GBufferPass
    Renderer --> GlobalSDF
    Renderer --> SurfaceAtlas
    Renderer --> DDGI
    Renderer --> LightPass
    Renderer --> ForwardPass
    Renderer --> PostFxPass
    
    GlobalSDF --> DDGI
    SurfaceAtlas --> DDGI
    DDGI --> LightPass
```

Sources: [Source/Engine/Renderer/Renderer.cpp:72-104](), [Source/Engine/Renderer/RenderList.h:199-232]()

### Key Rendering Entities (Code Mapping)

```mermaid
graph LR
    subgraph "Hardware Abstraction"
        GPU["GPUDevice"] -- "Creates" --> Context["GPUContext"]
        GPU -- "Manages" --> Resource["GPUResource"]
        Context -- "Records" --> Cmd["Draw/Dispatch"]
    end

    subgraph "Scene Organization"
        SR["SceneRendering"] -- "Populates" --> RL["RenderList"]
    end

    subgraph "Draw Call Logic"
        RL -- "Stores" --> DC["DrawCall"]
        DC -- "Uses" --> Mat["MaterialShader"]
    end

    GPU_Entity["GPUDevice.h"] -.-> GPU
    GPUContext_Entity["GPUContext.h"] -.-> Context
    RenderList_Entity["RenderList.h"] -.-> RL
    DrawCall_Entity["DrawCall.h"] -.-> DC
```

Sources: [Source/Engine/Renderer/RenderList.h:11-15](), [Source/Engine/Renderer/Renderer.cpp:59-108]()

## Rendering System Overview

Rendering execution is driven by `RenderTask` instances that orchestrate frames and utilize `RenderContext` and `RenderList` to gather draw calls from `SceneRendering` [Source/Engine/Level/Scene/SceneRendering.h](). The `Renderer` service registers all rendering passes—including geometry (`GBufferPass`), lighting (`ShadowsPass`, `LightPass`), and post-processing (`PostProcessingPass`, `TAA`, `FXAA`)—upon initialization [Source/Engine/Renderer/Renderer.cpp:77-107]().

For detailed information on draw call collection, culling, and passes, see [Rendering System Overview](#7.1).

Sources: [Source/Engine/Renderer/Renderer.cpp:77-107](), [Source/Engine/Renderer/RenderList.h:199-232]()

## Global Illumination System

Flax provides a real-time Global Illumination architecture centered around Signed Distance Fields (`GlobalSignDistanceFieldPass`), surface capturing (`GlobalSurfaceAtlasPass`), and Dynamic Diffuse Global Illumination (`DynamicDiffuseGlobalIlluminationPass`) probes [Source/Engine/Renderer/Renderer.cpp:102-104](). These passes compute cascading volume data and surface irradiance to support rich, dynamic indirect lighting without heavy offline baking.

For detailed information, see [Global Illumination System](#7.2).

Sources: [Source/Engine/Renderer/Renderer.cpp:102-104]()

## GPU Device and Graphics API Backends

The engine provides a low-level graphics hardware abstraction via `GPUDevice` and `GPUContext` [Source/Engine/Graphics/GPUDevice.h](). This layer handles resource creation (textures, buffers), pipeline state configuration (`GPUPipelineState`), and command list recording across multiple platform backends such as DirectX 11, DirectX 12, Vulkan, and WebGPU.

For detailed information, see [GPU Device and Graphics API Backends](#7.3).

Sources: [Source/Engine/Graphics/GPUDevice.h:39-41]()

## Material System

The material system translates visual node graphs or HLSL code templates into compiled shaders via `MaterialShader` and `MaterialInstance` [Source/Engine/Graphics/Materials/MaterialShader.h](). The `MaterialGenerator` compiles user intent into pipeline states optimized for deferred (`GBufferPass`), forward (`ForwardPass`), or terrain rendering.

For detailed information, see [Material System](#7.4).

Sources: [Source/Engine/Renderer/Renderer.cpp:83-86]()

## 2D Rendering and UI Rendering

The `Render2D` framework handles 2D drawing operations, including sprites, text layouts (`TextRender`), fonts (`FontAsset`), and GUI widgets. Actors like `SpriteRender` and `TextRender` integrate into the scene drawing pipeline by generating renderable geometry or submitting draw calls with custom material instances [Source/Engine/UI/SpriteRender.h:14-25](), [Source/Engine/UI/TextRender.h:22-45]().

For detailed information, see [2D Rendering and UI Rendering](#7.5).

Sources: [Source/Engine/UI/SpriteRender.h:14-25](), [Source/Engine/UI/TextRender.h:22-45]()

## Models, Meshes and Mesh Tooling

Model assets (`Model`, `SkinnedModel`) organize geometry into hierarchical `Mesh` structures with multiple LOD levels, collision proxies, and bounding volumes. The underlying model import tooling (`ModelTool`) processes external formats (such as FBX via Assimp/OpenFBX) into optimized GPU buffers and metadata.

For detailed information, see [Models, Meshes and Mesh Tooling](#7.6).

Sources: [Source/Engine/Content/Assets/Model.h](), [Source/Engine/UI/SpriteRender.cpp:19-20]()

---

