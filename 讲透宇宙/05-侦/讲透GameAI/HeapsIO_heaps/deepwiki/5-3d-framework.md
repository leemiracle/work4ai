<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 5 3D Framework · fetched 2026-11-12 -->

# 3D Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h3d/GPUCounter.hx
- h3d/impl/InstanceBuffer.hx
- h3d/impl/NullDriver.hx
- h3d/mat/PbrMaterialSetup.hx
- h3d/prim/Instanced.hx
- h3d/prim/MeshPrimitive.hx
- h3d/scene/GPUMeshBatch.hx
- h3d/scene/Mesh.hx
- h3d/scene/MeshBatch.hx
- h3d/scene/MultiMaterial.hx
- h3d/scene/Object.hx
- h3d/scene/RenderContext.hx
- h3d/scene/Scene.hx
- h3d/scene/Skin.hx
- h3d/scene/pbr/Environment.hx
- h3d/scene/pbr/Renderer.hx
- h3d/shader/InstanceIndirect.hx
- h3d/shader/pbr/AlphaMask.hx
- h3d/shader/pbr/CubeLod.hx
- h3d/shader/pbr/Lighting.hx

</details>



## Purpose and Scope

The 3D Framework provides the complete scene graph, rendering pipeline, and object management system for displaying 3D content. This document covers the overall architecture and how the major systems interact. For detailed information on specific subsystems, see:

- Scene and camera management: [Scene Management](#5.1)
- Object hierarchy and transforms: [Object Hierarchy](#5.2)
- Skeletal animation system: [Skeletal Animation](#5.3)
- Physically-based rendering: [PBR Rendering](#5.4)
- GPU-driven instancing: [Instanced Rendering](#5.5)

## Core Architecture

The 3D framework is built on a hierarchical scene graph where all 3D objects inherit from `h3d.scene.Object` and are organized under an `h3d.scene.Scene` root. The rendering pipeline transforms this scene graph into GPU draw calls through a multi-pass system.

### Scene Graph Structure

```mermaid
graph TB
    Scene["h3d.scene.Scene<br/>Root Container"]
    Camera["h3d.Camera<br/>View Projection"]
    Renderer["h3d.scene.Renderer<br/>Render Strategy"]
    LightSystem["h3d.scene.LightSystem<br/>Light Management"]
    
    Scene --> Camera
    Scene --> Renderer
    Scene --> LightSystem
    
    Object["h3d.scene.Object<br/>Transform Node"]
    Mesh["h3d.scene.Mesh<br/>Renderable Geometry"]
    MultiMaterial["h3d.scene.MultiMaterial<br/>Multi-Pass Mesh"]
    Skin["h3d.scene.Skin<br/>Skeletal Mesh"]
    MeshBatch["h3d.scene.MeshBatch<br/>Instanced Rendering"]
    
    Scene --> Object
    Object --> Mesh
    Mesh --> MultiMaterial
    MultiMaterial --> Skin
    Mesh --> MeshBatch
    
    Primitive["h3d.prim.Primitive<br/>Vertex/Index Data"]
    Material["h3d.mat.Material<br/>Shader/Texture Data"]
    
    Mesh --> Primitive
    Mesh --> Material
    
    style Scene fill:#f9f9f9
    style Mesh fill:#f9f9f9
    style Renderer fill:#f9f9f9
```

**Sources:** [h3d/scene/Scene.hx:6-21](), [h3d/scene/Object.hx:66-72](), [h3d/scene/Mesh.hx:7-17](), [h3d/scene/MultiMaterial.hx:3-5](), [h3d/scene/Skin.hx:6-18]()

### Component Responsibilities

| Component | Primary Responsibility | Key File |
|-----------|----------------------|----------|
| `Scene` | Root container, event handling, frame orchestration | [h3d/scene/Scene.hx:6-12]() |
| `Object` | Transform hierarchy, visibility, culling flags | [h3d/scene/Object.hx:66-165]() |
| `Mesh` | Geometry rendering, material binding, LOD selection | [h3d/scene/Mesh.hx:7-37]() |
| `RenderContext` | Rendering state, shader globals, pass management | [h3d/scene/RenderContext.hx:24-80]() |
| `Renderer` | Multi-pass rendering strategy (e.g., PBR) | [h3d/scene/pbr/Renderer.hx:69-105]() |

**Sources:** [h3d/scene/Scene.hx:6-21](), [h3d/scene/Object.hx:66-165](), [h3d/scene/Mesh.hx:7-37](), [h3d/scene/RenderContext.hx:24-80](), [h3d/scene/pbr/Renderer.hx:69-105]()

## Object Hierarchy System

The `Object` class provides the foundation for all 3D scene elements. Every object maintains a transform (position, rotation, scale) relative to its parent and can contain child objects.

### Transform and Position Management

```mermaid
graph LR
    LocalTransform["Local Transform<br/>x, y, z<br/>scaleX, scaleY, scaleZ<br/>qRot"]
    ParentTransform["parent.absPos"]
    
    LocalTransform --> SyncPos["syncPos()"]
    ParentTransform --> SyncPos
    
    SyncPos --> AbsPos["absPos<br/>Absolute World Matrix"]
    
    style AbsPos fill:#f9f9f9
```

**Sources:** [h3d/scene/Object.hx:180-211]()

### Object Flags System

Objects maintain state through a compact flags system defined in `ObjectFlags`:

| Flag | Purpose | Usage |
|------|---------|-------|
| `FVisible` | Visibility toggle | Rendering and event handling |
| `FCulled` | Frustum culling result | Performance optimization |
| `FPosChanged` | Transform invalidation | Absolute position recalculation |
| `FAlwaysSyncAnimation` | Force animation updates | When object not visible |
| `FInheritCulled` | Propagate culling | To child objects |
| `FFixedPosition` | Static object optimization | Skip sync for static objects |
| `FIgnoreBounds` | Bounds calculation | Exclude from getBounds() |

**Sources:** [h3d/scene/Object.hx:3-59]()

## Rendering Pipeline

The rendering pipeline transforms the scene graph into GPU commands through multiple stages: synchronization, emission, pass organization, and rendering.

### Frame Rendering Flow

```mermaid
graph TB
    Start["Scene.render()"]
    
    Start --> SyncStart["ctx.start()<br/>Initialize frame state"]
    
    SyncStart --> Emit["emit(ctx)<br/>Generate PassObjects"]
    
    Emit --> RendererProcess["renderer.process()"]
    
    RendererProcess --> DrawCalls["GPU Draw Calls"]
    
    subgraph "Emit Phase"
        Emit
    end
    
    subgraph "Render Phase"
        RendererProcess
        DrawCalls
    end
    
    style SyncStart fill:#f9f9f9
    style RendererProcess fill:#f9f9f9
```

**Sources:** [h3d/scene/Scene.hx:64-67](), [h3d/scene/RenderContext.hx:147-164](), [h3d/scene/Mesh.hx:108-113]()

### Pass Object System

During the emit phase, objects generate `PassObject` instances that link geometry to material passes:

```mermaid
graph LR
    Object["Object"] --> Emit["emit(ctx)"]
    Material["Material"] --> EmitPass["ctx.emitPass(pass, obj)"]
    
    Emit --> EmitPass
    
    EmitPass --> PassObject["PassObject<br/>{ pass, obj, index }"]
    
    PassObject --> Renderer["Renderer.process()"]
    
    style PassObject fill:#f9f9f9
```

**Sources:** [h3d/scene/Mesh.hx:108-113](), [h3d/scene/RenderContext.hx:179-194]()

## RenderContext and State Management

`RenderContext` manages per-frame rendering state, shader globals, and GPU resource binding. It maintains shared state across all rendering operations.

### Global Shader Variables

The context exposes shader globals through the `@global` macro system:

| Global Variable | Type | Purpose |
|-----------------|------|---------|
| `camera.view` | `h3d.Matrix` | View matrix |
| `camera.proj` | `h3d.Matrix` | Projection matrix |
| `camera.viewProj` | `h3d.Matrix` | Combined view-projection |
| `camera.position` | `h3d.Vector` | Camera world position |
| `global.modelView` | `h3d.Matrix` | Object transform |
| `global.time` | `Float` | Elapsed time |
| `global.frame` | `Int` | Frame counter |

**Sources:** [h3d/scene/RenderContext.hx:50-70]()

## Material and Shader System

Materials define the visual appearance of objects by combining textures and shaders.

### Material Structure

A `Material` contains one or more `Pass` objects, each representing a rendering pass (e.g., opaque, alpha, shadow):

```mermaid
graph TB
    Material["h3d.mat.Material"]
    
    Material --> MainPass["mainPass<br/>Primary rendering"]
    
    MainPass --> PassShaders["Shader List"]
    
    style Material fill:#f9f9f9
```

**Sources:** [h3d/scene/Mesh.hx:17](), [h3d/scene/RenderContext.hx:138-145]()

## Mesh Specializations

The framework provides specialized mesh classes for different rendering scenarios:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `Mesh` | Single primitive with one material | Base rendering, LOD support |
| `MultiMaterial` | Multiple materials per mesh | Material per submesh |
| `Skin` | Skeletal animation | Joint hierarchy, bone matrices |
| `MeshBatch` | CPU-side instancing | Batch many instances, shared shaders |
| `GPUMeshBatch` | GPU-side instancing | GPU culling, GPU LOD selection |

**Sources:** [h3d/scene/Mesh.hx:7-17](), [h3d/scene/MultiMaterial.hx:3-9](), [h3d/scene/Skin.hx:6-18](), [h3d/scene/MeshBatch.hx:20-83](), [h3d/scene/GPUMeshBatch.hx:5-43]()

## Instanced Rendering System

For rendering many identical objects efficiently, the framework provides `MeshBatch` and `GPUMeshBatch` classes.

### MeshBatch Architecture

`MeshBatch` batches multiple instances into a single draw call:

```mermaid
graph TB
    Begin["begin()"]
    
    EmitLoop["Loop: emitInstance()"]
    
    EmitLoop --> MoreInstances{More?}
    MoreInstances -->|No| Flush["flush()"]
    
    Flush --> BatchDraw["Single instanced draw call"]
    
    style BatchDraw fill:#f9f9f9
```

**Sources:** [h3d/scene/MeshBatch.hx:156-186](), [h3d/prim/Instanced.hx:71-83]()

## Skeletal Animation System

The `Skin` class implements skeletal animation by transforming vertices using weighted bone matrices.

### Joint Hierarchy and Skinning

```mermaid
graph TB
    Skin["h3d.scene.Skin<br/>Runtime animated mesh"]
    
    Skin --> JointsData["jointsData: Array<JointData><br/>Per-joint runtime state"]
    Skin --> CurrentPalette["currentPalette: Array<Matrix><br/>Bone transforms"]
    
    SyncJoints["syncJoints()"]
    Skin --> SyncJoints
    
    style CurrentPalette fill:#f9f9f9
```

**Sources:** [h3d/scene/Skin.hx:6-18,71-81,196-204]()

## PBR Rendering Pipeline

The `h3d.scene.pbr.Renderer` implements a physically-based rendering pipeline.

### PBR Rendering Stages

```mermaid
graph TB
    GBuffer["G-Buffer Textures<br/>albedo, normal, pbr, depth"]
    
    GBuffer --> Lighting["Lighting Pass"]
    
    Lighting --> DirectLights["Direct Lighting"]
    Lighting --> IndirectLights["Indirect Lighting"]
    
    DirectLights --> HDR["HDR Target"]
    IndirectLights --> HDR
    
    style GBuffer fill:#f9f9f9
    style HDR fill:#f9f9f9
```

**Sources:** [h3d/scene/pbr/Renderer.hx:89-100,116-146]()

### Environment Lighting

The PBR pipeline uses pre-filtered environment maps for image-based lighting:

**Sources:** [h3d/scene/pbr/Environment.hx:212-234](), [h3d/shader/pbr/Lighting.hx:3-102]()

## Advanced Features Summary

### LOD System

Meshes support multiple levels of detail that are automatically selected based on screen-space size:

**Sources:** [h3d/scene/Mesh.hx:87-106,148-165]()

### Culling and Visibility

Objects can be culled based on frustum visibility or custom colliders:

**Sources:** [h3d/scene/Object.hx:99-109,164-176]()

---

