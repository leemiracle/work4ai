<!-- source: DeepWiki mcp.deepwiki.com · repo layabox/LayaAir · page 6 3D Rendering System · fetched 2026-11-12 -->

# 3D Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/layaAir/laya/d3/core/BaseCamera.ts
- src/layaAir/laya/d3/core/Camera.ts
- src/layaAir/laya/d3/core/MeshRenderer.ts
- src/layaAir/laya/d3/core/MeshSprite3D.ts
- src/layaAir/laya/d3/core/RenderableSprite3D.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SimpleSkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts
- src/layaAir/laya/d3/core/SkinnedMeshSprite3D.ts
- src/layaAir/laya/d3/core/Sprite3D.ts
- src/layaAir/laya/d3/core/material/PBRStandardMaterial.ts
- src/layaAir/laya/d3/core/render/BaseRender.ts
- src/layaAir/laya/d3/core/scene/Scene3D.ts
- src/layaAir/laya/d3/shader/ShaderInit3D.ts

</details>



## Purpose and Scope

The 3D Rendering System is responsible for rendering three-dimensional scenes in LayaAir. This system manages the complete pipeline from scene graph representation to pixel output, including object culling, material application, lighting calculations, and post-processing effects.

This document provides an overview of the 3D rendering architecture and the relationships between its major components. For detailed information on specific subsystems:
- Scene setup and component architecture: see [Scene3D, Camera, and Component Architecture](#6.1)
- Material system and render element creation: see [3D Rendering Pipeline and Materials](#6.2)
- Shader compilation and lighting systems: see [Shader System, PBR, and Clustered Lighting](#6.3)
- Shadow generation and visibility culling: see [Shadow Mapping, Frustum Culling, and Post-Processing 3D](#6.4)
- Environment and Sky rendering: see [Reflection Probes, Volumetric GI, and Sky Rendering](#6.5)
- Modern graphics backend: see [WebGPU Render Driver](#6.6)

For 2D rendering, see [2D Rendering System](#5). For resource loading, see [Resource Management](#4).

---

## Core Architecture

The 3D rendering system is built around several interconnected components that work together to transform a scene graph into rendered output.

### System Components Overview

```mermaid
graph TB
    subgraph "Scene Container"
        Scene3D["Scene3D<br/>- Lighting state<br/>- VolumeManager<br/>- SceneRenderManager"]
    end
    
    subgraph "Scene Graph"
        Sprite3D["Sprite3D<br/>Transform hierarchy"]
        RenderableSprite3D["RenderableSprite3D<br/>Base for renderable objects"]
        MeshSprite3D["MeshSprite3D<br/>Static mesh objects"]
        SkinnedMeshSprite3D["SkinnedMeshSprite3D<br/>Animated characters"]
    end
    
    subgraph "Renderer Components"
        BaseRender["BaseRender<br/>Base renderer component"]
        MeshRenderer["MeshRenderer<br/>Static mesh rendering"]
        SkinnedMeshRenderer["SkinnedMeshRenderer<br/>Skinned mesh rendering"]
        SkyRenderer["SkyRenderer<br/>Sky rendering"]
    end
    
    subgraph "Camera System"
        BaseCamera["BaseCamera<br/>Base camera properties"]
        Camera["Camera<br/>- Viewport<br/>- Projection<br/>- Render orchestration"]
    end
    
    subgraph "Rendering Management"
        SceneRenderManager["SceneRenderManager<br/>Tracks all renderables"]
        VolumeManager["VolumeManager<br/>Post-processing volumes"]
        RenderContext3D["RenderContext3D<br/>Per-frame state"]
    end
    
    Scene3D --> SceneRenderManager
    Scene3D --> VolumeManager
    Scene3D --> Sprite3D
    Scene3D --> Camera
    
    Sprite3D --> RenderableSprite3D
    RenderableSprite3D --> MeshSprite3D
    RenderableSprite3D --> SkinnedMeshSprite3D
    
    MeshSprite3D --> MeshRenderer
    SkinnedMeshSprite3D --> SkinnedMeshRenderer
    Scene3D --> SkyRenderer
    
    BaseRender --> MeshRenderer
    BaseRender --> SkinnedMeshRenderer
    
    BaseCamera --> Camera
    
    Camera --> RenderContext3D
    SceneRenderManager --> BaseRender
```

**Sources**: [src/layaAir/laya/d3/core/scene/Scene3D.ts:67-160](), [src/layaAir/laya/d3/core/Camera.ts:108-148](), [src/layaAir/laya/d3/core/render/BaseRender.ts:72-150](), [src/layaAir/laya/d3/core/MeshRenderer.ts:30-67]()

### Component Relationships

```mermaid
graph LR
    Node["Node<br/>Display hierarchy base"] --> Sprite["Sprite<br/>2D display object"]
    Node --> Sprite3D["Sprite3D<br/>3D scene node"]
    
    Sprite3D --> Transform3D["Transform3D<br/>Position/Rotation/Scale"]
    Sprite3D --> Components["Component[]<br/>Attached components"]
    
    Components --> BaseRender["BaseRender<br/>Rendering component"]
    
    BaseRender --> RenderElements["RenderElement[]<br/>Per-submesh render data"]
    BaseRender --> Materials["Material[]<br/>Rendering materials"]
    
    RenderElements --> Geometry["GeometryElement<br/>Mesh data"]
    RenderElements --> Material["Material<br/>Rendering settings"]
    
    subgraph "Driver Interface"
        IBaseRenderNode["IBaseRenderNode<br/>Design-space Render Data"]
        IRenderElement3D["IRenderElement3D<br/>Driver-space Render Item"]
    end
    
    BaseRender --> IBaseRenderNode
    RenderElements --> IRenderElement3D
```

**Sources**: [src/layaAir/laya/d3/core/render/BaseRender.ts:172-185](), [src/layaAir/laya/d3/core/render/RenderElement.ts:14-32](), [src/layaAir/laya/d3/core/MeshRenderer.ts:67-70](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:157-160]()

---

## Scene Graph Hierarchy

The scene graph in LayaAir 3D follows an entity-component architecture where `Sprite3D` nodes form a tree hierarchy, and components provide functionality.

### Node Hierarchy

The base `Node` class provides the fundamental tree structure [src/layaAir/laya/d3/core/scene/Scene3D.ts:56](). `Sprite3D` extends this with 3D-specific functionality:

| Feature | Implementation | Location |
|---------|----------------|----------|
| Transform hierarchy | `Transform3D` | [src/layaAir/laya/d3/core/Camera.ts:31]() |
| Component attachment | `Component` base | [src/layaAir/laya/d3/core/render/BaseRender.ts:7]() |
| Renderable base | `RenderableSprite3D` | [src/layaAir/laya/d3/core/RenderableSprite3D.ts:16]() |

### Component System

Renderable objects attach a `BaseRender`-derived component to become visible. The `BaseRender` class provides:

- **Material management**: Shared materials array [src/layaAir/laya/d3/core/render/BaseRender.ts:3]()
- **Render element creation**: Per-submesh `RenderElement` objects created via `_createRenderElement()` [src/layaAir/laya/d3/core/MeshRenderer.ts:78-80]()
- **Lighting integration**: Support for Reflection Probes and Volumetric GI [src/layaAir/laya/d3/core/render/BaseRender.ts:10-19]()

---

## Rendering Pipeline Flow

The rendering process begins when `Camera.render()` is called. The pipeline is orchestrated by the `IRender3DProcess` implementation [src/layaAir/laya/d3/core/Camera.ts:29]().

### High-Level Rendering Flow

```mermaid
graph TB
    Start["Camera.render(scene)"] --> Prepare["_prepareSceneToRender()<br/>Update Scene Uniforms"]
    Prepare --> Cull["Frustum Culling<br/>SceneRenderManager.cull()"]
    
    Cull --> Shadow["ShadowCasterPass<br/>Generate Shadow Maps"]
    Shadow --> Depth["DepthPass<br/>Generate Depth Texture"]
    
    Depth --> Opaque["Forward Opaque Pass<br/>BaseRender Elements"]
    Opaque --> Sky["SkyRenderer.renderUpdate()<br/>SkyBox/SkyDome"]
    
    Sky --> Transparent["Forward Transparent Pass<br/>Alpha Blending"]
    Transparent --> Post["PostProcess<br/>Bloom/DOF/ColorGrading"]
```

**Sources**: [src/layaAir/laya/d3/core/Camera.ts:148-178](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:19-20]()

### Render Context and State

`RenderContext3D` maintains per-frame rendering state, including update masks for scenes [src/layaAir/laya/d3/core/scene/Scene3D.ts:143-149]() and cameras [src/layaAir/laya/d3/core/Camera.ts:149-155]().

---

## Scene Management

### Scene3D Class

`Scene3D` is the root container for all 3D content [src/layaAir/laya/d3/core/scene/Scene3D.ts:68](). Key responsibilities include:

- **Lighting Global State**: Maintains fog parameters [src/layaAir/laya/d3/core/scene/Scene3D.ts:79-81]() and global light buffers [src/layaAir/laya/d3/core/scene/Scene3D.ts:83-87]().
- **Shadow Management**: Owns the `ShadowCasterPass` [src/layaAir/laya/d3/core/scene/Scene3D.ts:72]().
- **Physics**: Manages `PhysicsSettings` [src/layaAir/laya/d3/core/scene/Scene3D.ts:74]().
- **Sky Rendering**: Contains the `SkyRenderer` for environment background [src/layaAir/laya/d3/resource/models/SkyRenderer.ts:11]().

### SceneRenderManager

Tracks all renderable objects. When a `BaseRender` is active, it is managed by the scene's `SceneRenderManager` to be considered for culling and drawing [src/layaAir/laya/d3/core/scene/Scene3D.ts:33]().

---

## Camera System

### Camera Architecture

The camera system defines the view into the 3D world:
- **Clear Flags**: Controls how the viewport is cleared via `CameraClearFlags` [src/layaAir/laya/d3/core/Camera.ts:67-93]().
- **Rendering Result**: Can render a scene to a specific `RenderTexture` via `drawRenderTextureByScene` [src/layaAir/laya/d3/core/Camera.ts:178-208]().
- **Depth Texture**: Supports generating depth maps via `DepthPass` [src/layaAir/laya/d3/core/Camera.ts:164]().

### Viewport and Projection

Cameras manage `Viewport` [src/layaAir/laya/d3/core/Camera.ts:33]() and `BoundFrustum` [src/layaAir/laya/d3/core/Camera.ts:5]() for spatial calculations and culling.

---

## Renderer Components

### BaseRender Hierarchy

All renderable components derive from `BaseRender` [src/layaAir/laya/d3/core/render/BaseRender.ts:72]():

| Renderer Type | Purpose | Implementation |
|---------------|---------|----------------|
| `MeshRenderer` | Static mesh rendering | [src/layaAir/laya/d3/core/MeshRenderer.ts:30]() |
| `SkinnedMeshRenderer` | Skeletal animation | [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:29]() |
| `SimpleSkinnedMeshRenderer` | Texture-baked animation | [src/layaAir/laya/d3/core/SimpleSkinnedMeshRenderer.ts:17]() |

### Render Element Creation

Each renderer creates `RenderElement` instances to bridge logic with the render driver. For example, `MeshRenderer` creates `SubMeshRenderElement` [src/layaAir/laya/d3/core/MeshRenderer.ts:78-80](), while `SkinnedMeshRenderer` creates `SkinRenderElement` [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:180-183]().

---

## Shadow Mapping

### ShadowCasterPass

`ShadowCasterPass` handles the generation of shadow maps for directional and spot lights [src/layaAir/laya/d3/core/scene/Scene3D.ts:20](). It is integrated into the scene rendering lifecycle.

---

## Initialization

3D rendering is initialized via static `__init__` methods across core classes:
- **BaseCamera**: Registers global camera uniforms like `u_CameraPos`, `u_View`, and `u_Projection` [src/layaAir/laya/d3/core/BaseCamera.ts:113-130]().
- **Scene3D**: Registers global scene uniforms like `FOGCOLOR` and `SUNLIGHTDIRECTION` [src/layaAir/laya/d3/core/scene/Scene3D.ts:168-170]().
- **MeshRenderer**: Registers mesh-specific shader defines like `UV`, `COLOR`, and `GPU_INSTANCE` [src/layaAir/laya/d3/core/MeshRenderer.ts:38-46]().
- **SkinnedMeshRenderer**: Sets up bone-related uniforms and the `u_Bones` array [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:39-47]().

**Sources**: [src/layaAir/laya/d3/core/BaseCamera.ts:113-130](), [src/layaAir/laya/d3/core/scene/Scene3D.ts:168-170](), [src/layaAir/laya/d3/core/MeshRenderer.ts:38-46](), [src/layaAir/laya/d3/core/SkinnedMeshRenderer.ts:39-47]()

---

