<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 6 Advanced Rendering Pipelines · fetched 2026-11-12 -->

# Advanced Rendering Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- packages/dev/core/src/FrameGraph/Node/Blocks/Rendering/baseObjectRendererBlock.ts
- packages/dev/core/src/FrameGraph/Node/Blocks/Rendering/geometryRendererBlock.ts
- packages/dev/core/src/FrameGraph/Node/Blocks/Rendering/objectRendererBlock.ts
- packages/dev/core/src/FrameGraph/Node/Blocks/index.ts
- packages/dev/core/src/FrameGraph/Node/nodeRenderGraph.ts
- packages/dev/core/src/FrameGraph/Passes/renderPass.ts
- packages/dev/core/src/FrameGraph/Tasks/Rendering/objectRendererTask.ts
- packages/dev/core/src/FrameGraph/Tasks/Texture/clearTextureTask.ts
- packages/dev/core/src/FrameGraph/Tasks/Texture/generateMipMapsTask.ts
- packages/dev/core/src/FrameGraph/frameGraph.ts
- packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts
- packages/dev/core/src/FrameGraph/frameGraphTask.ts
- packages/dev/core/src/FrameGraph/frameGraphTextureManager.ts
- packages/dev/core/src/FrameGraph/index.ts
- packages/dev/core/src/Materials/Textures/renderTargetTexture.ts
- packages/dev/core/src/PostProcesses/index.ts
- packages/dev/core/src/Rendering/objectRenderer.ts
- packages/dev/gui/src/2D/FrameGraph/guiTask.ts
- packages/dev/gui/src/2D/FrameGraph/renderGraphGUIBlock.ts
- packages/tools/nodeRenderGraphEditor/src/blockTools.ts
- packages/tools/nodeRenderGraphEditor/src/components/nodeList/nodeListComponent.tsx
- packages/tools/nodeRenderGraphEditor/src/components/preview/previewManager.ts

</details>



## Purpose and Scope

This page presents a high-level overview of Babylon.js's advanced rendering techniques that extend beyond basic forward rendering. It introduces the modular and declarative `FrameGraph` system alongside multi-render target handling in pre-pass rendering, post-processing pipelines, and sophisticated lighting and shadow algorithms. These components enable efficient, extensible, and feature-rich rendering workflows appropriate for complex visual effects.

Detailed information on these topics is covered in the child pages:

- [Pre-Pass Renderer and Multi-Render Targets](#6.1): Covers the `PrePassRenderer` that enables simultaneous writing to multiple textures (such as position, normal, depth, velocity), along with the `GeometryBufferRenderer` and depth peeling techniques for order-independent transparency.
- [Post-Processing Effects](#6.2): Documents the comprehensive post-processing system, including built-in render pipelines like SSR, SSAO, TAA, and the lightweight post-process variants designed for FrameGraph integration.
- [FrameGraph and Node Render Graph](#6.3): Details the FrameGraph system for declarative pipeline construction, management of rendering tasks, passes, texture lifetimes, and the visual NodeRenderGraph editor.
- [IBL Shadows and Global Illumination](#6.4): Details the Image-Based Lighting (IBL) shadow system with voxel tracing and the Reflective Shadow Map (RSM) pipeline for global illumination.

---

## System Architecture Overview

Babylon.js’s advanced rendering architecture revolves around the `FrameGraph` system, which represents the rendering workflow as a graph of declarative tasks. Each task is a unit of GPU work—rendering objects, generating geometry buffers, performing post-process effects, or managing resources.

The `NodeRenderGraph` provides a user-friendly visual editor and a declarative interface to assemble and manipulate the FrameGraph, which is then compiled and executed for real-time rendering [packages/dev/core/src/FrameGraph/Node/nodeRenderGraph.ts:164-182]().

Key components involved include:

- **ObjectRenderer**: Primitive class responsible for rendering scene objects such as meshes, particles, and sprites into the currently bound render target, managing different modes like opaque, transparent, and depth-only passes [packages/dev/core/src/Rendering/objectRenderer.ts:45-159]().
- **FrameGraphTextureManager**: Oversees texture allocation and lifetime, optimizing GPU memory use by reusing textures wherever possible [packages/dev/core/src/FrameGraph/frameGraph.ts:31-185]().
- **FrameGraphGeometryRendererTask**: Specialized task for rendering geometry attributes into multiple render targets, producing G-Buffer outputs such as world normals, depth, and velocity maps [packages/dev/core/src/FrameGraph/Tasks/Rendering/geometryRendererTask.ts:42-162]().

### Component Relationship Diagram

```mermaid
graph TD
    title "Component Relationship Overview"
    Scene["Scene"] -- "manages" --> FrameGraph["FrameGraph"]
    FrameGraph -- "contains" --> FrameGraphTask["FrameGraphTask[]"]
    FrameGraph -- "uses" --> FrameGraphTextureManager["FrameGraphTextureManager"]
    NodeRenderGraph["NodeRenderGraph"] -- "builds and controls" --> FrameGraph
    FrameGraph -- "executes via" --> FrameGraphRenderContext["FrameGraphRenderContext"]

    subgraph "Rendering Tasks"
        FrameGraphObjectRendererTask["FrameGraphObjectRendererTask"]
        FrameGraphGeometryRendererTask["FrameGraphGeometryRendererTask"]
    end

    subgraph "Core Renderers"
        ObjectRenderer["ObjectRenderer"]
        ThinDepthPeelingRenderer["ThinDepthPeelingRenderer"]
    end

    FrameGraphTask --> FrameGraphObjectRendererTask
    FrameGraphTask --> FrameGraphGeometryRendererTask
    FrameGraphObjectRendererTask -- "uses" --> ObjectRenderer
    FrameGraphObjectRendererTask -- "supports OIT with" --> ThinDepthPeelingRenderer
```

Sources:  
[packages/dev/core/src/FrameGraph/frameGraph.ts:31-185](),  
[packages/dev/core/src/Rendering/objectRenderer.ts:45-159](),  
[packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:43-65](),  
[packages/dev/core/src/FrameGraph/Tasks/Rendering/objectRendererTask.ts:31-198](),  
[packages/dev/core/src/FrameGraph/Tasks/Rendering/geometryRendererTask.ts:42-162](),  
[packages/dev/core/src/FrameGraph/Node/nodeRenderGraph.ts:164-182](),  
[packages/dev/core/src/Rendering/thinDepthPeelingRenderer.pure.ts:25-25]()  

---

## FrameGraph and Node Render Graph

The `FrameGraph` is the core orchestrator, representing a frame’s rendering as a set of tasks and passes that manage GPU work efficiently [packages/dev/core/src/FrameGraph/frameGraph.ts:31-183](). Tasks describe operations such as rendering objects, clearing textures, generating shadows, and executing post-processes.

Texture management and lifetime are handled by the `FrameGraphTextureManager`, which supports optimizations like texture reuse to minimize GPU memory use [packages/dev/core/src/FrameGraph/frameGraph.ts:115-117](). The rendering happens through `FrameGraphRenderContext`, which encapsulates render target bindings, clearing, and draw calls [packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:43-152]().

The `NodeRenderGraph` builds on this by providing a visual and declarative system for composing FrameGraph tasks and resources using modular blocks such as object renderers, post-process effects, and resource containers [packages/tools/nodeRenderGraphEditor/src/blockTools.ts:18-75]().

For comprehensive details and API documentation, consult the child page: [FrameGraph and Node Render Graph](#6.3).

Sources:  
[packages/dev/core/src/FrameGraph/frameGraph.ts:31-183](),  
[packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:43-152](),  
[packages/tools/nodeRenderGraphEditor/src/blockTools.ts:18-75]()

---

## Pre-Pass and Geometry Rendering

Babylon.js supports multi-render target (MRT) rendering to simultaneously output scene attributes such as world positions, normals, depth, and velocity. This enables efficient deferred rendering and screen-space effects.

The `FrameGraphObjectRendererTask` allows rendering of objects into one or more textures bound as MRTs [packages/dev/core/src/FrameGraph/Tasks/Rendering/objectRendererTask.ts:31-35](). This flexibility supports complex pipelines where multiple data buffers are needed per frame.

Specialized `FrameGraphGeometryRendererTask` produces standard G-Buffer outputs, including textures like `geometryWorldNormalTexture`, `geometryViewDepthTexture`, and `geometryVelocityTexture`. These are essential for lighting and post-processing calculations [packages/dev/core/src/FrameGraph/Tasks/Rendering/geometryRendererTask.ts:104-162]().

| Feature               | Primary Class                | Purpose                                                                                                 |
|-----------------------|-----------------------------|---------------------------------------------------------------------------------------------------------|
| Object Rendering      | `ObjectRenderer`             | Renders scene meshes, particles, and sprites to a render target                                         |
| Multi-Render Target Task | `FrameGraphObjectRendererTask` | FrameGraph task that supports multiple render targets for objects rendering                             |
| Geometry Buffer Task  | `FrameGraphGeometryRendererTask` | Specialized FrameGraph task for generating G-Buffers for deferred rendering                            |
| Geometry Buffer Support | `GeometryBufferRenderer`   | Core utility to generate scene geometry into MRTs, supporting deferred shading and effects             |

These systems rely on shaders capable of outputting multiple render targets simultaneously, optimizing performance for advanced effects.

For technical implementation and usage, see the child page: [Pre-Pass Renderer and Multi-Render Targets](#6.1).

Sources:  
[packages/dev/core/src/Rendering/objectRenderer.ts:45-159](),  
[packages/dev/core/src/FrameGraph/Tasks/Rendering/objectRendererTask.ts:31-66](),  
[packages/dev/core/src/FrameGraph/Tasks/Rendering/geometryRendererTask.ts:104-162](),  
[packages/dev/core/src/Rendering/geometryBufferRenderer.ts:5-8]()

---

## Post-Processing and Effect Pipelines

Post-processing uses full-screen shader passes to enhance the final rendered image with effects such as bloom, motion blur, SSAO, TAA, and screen-space reflections.

Babylon.js includes a rich library of post-process effects, many of which have "Thin" versions optimized for integration within the FrameGraph and Node Render Graph systems. These variants are designed to be tree-shakeable and avoid side effects, enabling efficient inclusion in custom rendering pipelines [packages/dev/core/src/PostProcesses/index.ts:36-57](). 

Within the FrameGraph ecosystem, post-processing is expressed as tasks that operate on textures managed by the frame graph, leveraging `FrameGraphRenderContext` for resource binding, clearing, and copy operations [packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:122-151]().

For detailed coverage of all post-processing effects and pipelines, including SSR, SSAO, TAA, and the default pipeline, refer to: [Post-Processing Effects](#6.2).

Sources:  
[packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:122-151](),  
[packages/dev/core/src/PostProcesses/index.ts:36-57]()

---

## Data Flow: FrameGraph Execution

Rendering proceeds through a sequence of well-defined stages:

1. **Graph Compilation:** The `NodeRenderGraph` compiles visual nodes into a `FrameGraph` instance, structuring tasks and dependencies [packages/dev/core/src/FrameGraph/Node/nodeRenderGraph.ts:164-182]().
2. **Resource Management:** `FrameGraphTextureManager` handles allocation and recycling of GPU textures during the render frame setup [packages/dev/core/src/FrameGraph/frameGraph.ts:115-117]().
3. **Task Execution:** The `FrameGraph` executes all registered tasks sequentially or as dictated by the graph dependencies [packages/dev/core/src/FrameGraph/frameGraph.ts:172-183]().
4. **Rendering Context:** Each task runs within `FrameGraphRenderContext`, which ensures correct render target setup, clearing, and drawing [packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:104-112]().

### FrameGraph Execution Flow Diagram

```mermaid
flowchart LR
    subgraph "Composition Space"
        NodeRenderGraph["NodeRenderGraph"] -- "compiles/builds" --> FrameGraph["FrameGraph"]
    end

    subgraph "Task Space"
        FrameGraph -- "manages" --> FrameGraphObjectRendererTask["FrameGraphObjectRendererTask"]
        FrameGraph -- "manages" --> FrameGraphGeometryRendererTask["FrameGraphGeometryRendererTask"]
    end

    subgraph "Context Space"
        FrameGraph -- "executes via" --> FrameGraphRenderContext["FrameGraphRenderContext"]
        FrameGraphRenderContext -- "binds/clears" --> FrameGraphRenderTarget["FrameGraphRenderTarget"]
    end

    subgraph "GPU Resource Space"
        FrameGraphTextureManager["FrameGraphTextureManager"] -- "allocates/reuses" --> Texture["InternalTexture"]
    end
```

Sources:  
[packages/dev/core/src/FrameGraph/frameGraph.ts:115-120](),  
[packages/dev/core/src/FrameGraph/frameGraphRenderContext.ts:104-112](),  
[packages/dev/core/src/FrameGraph/Tasks/Rendering/objectRendererTask.ts:31-64](),  
[packages/dev/core/src/FrameGraph/Node/nodeRenderGraph.ts:164-182]()

---

## Global Illumination and Shadows

Babylon.js integrates advanced lighting pipelines within the FrameGraph that support global illumination and physically based shadows:

- The `FrameGraphGeometryRendererTask` supplies essential geometry buffers such as world-space normals and depth for shading calculations [packages/dev/core/src/FrameGraph/Tasks/Rendering/geometryRendererTask.ts:125-140]().
- Shadow generation integrates as dedicated blocks and tasks in the NodeRenderGraph, including cascaded shadow maps and standard shadow generators [packages/tools/nodeRenderGraphEditor/src/blockTools.ts:24-26]().
- Image-Based Lighting (IBL) shadows use a voxel tracing pipeline with accumulation and spatial blurring, represented in the graph by `NodeRenderGraphIblShadowsRendererBlock` [packages/tools/nodeRenderGraphEditor/src/blockTools.ts:49]().

Reflective Shadow Maps (RSM) provide a mechanism for real-time indirect illumination through capturing reflected light in shadow maps, enhancing scene realism.

For full details and technical insight, consult the child page: [IBL Shadows and Global Illumination](#6.4).

Sources:  
[packages/dev/core/src/FrameGraph/Tasks/Rendering/geometryRendererTask.ts:125-140](),  
[packages/tools/nodeRenderGraphEditor/src/blockTools.ts:24-26](),  
[packages/tools/nodeRenderGraphEditor/src/blockTools.ts:49]()  

---

This overview presents the key aspects of Babylon.js’s advanced rendering pipelines. For deeper understanding, practical examples, and API references, please explore the linked child pages specializing in each topic.

---

