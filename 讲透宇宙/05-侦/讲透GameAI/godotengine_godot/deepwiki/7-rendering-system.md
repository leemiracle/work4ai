<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 7 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/classes/RenderingServer.xml
- drivers/gles3/rasterizer_gles3.cpp
- drivers/gles3/rasterizer_gles3.h
- drivers/gles3/shader_gles3.cpp
- drivers/gles3/shader_gles3.h
- drivers/gles3/shaders/SCsub
- drivers/gles3/storage/config.cpp
- drivers/gles3/storage/config.h
- drivers/gles3/storage/utilities.cpp
- drivers/gles3/storage/utilities.h
- servers/rendering/dummy/rasterizer_dummy.h
- servers/rendering/renderer_compositor.cpp
- servers/rendering/renderer_compositor.h
- servers/rendering/renderer_rd/renderer_compositor_rd.cpp
- servers/rendering/renderer_rd/renderer_compositor_rd.h
- servers/rendering/renderer_rd/storage_rd/utilities.cpp
- servers/rendering/renderer_scene_cull.cpp
- servers/rendering/renderer_scene_cull.h
- servers/rendering/renderer_scene_render.h
- servers/rendering/renderer_viewport.cpp
- servers/rendering/renderer_viewport.h
- servers/rendering/rendering_method.h
- servers/rendering/rendering_server_default.cpp
- servers/rendering/rendering_server_default.h

</details>



This page provides an architectural overview of Godot's rendering system: the `RenderingServer` public API, the `RenderingDevice` GPU abstraction, scene culling, viewport management, and the available rendering pipelines. It covers how these layers connect from scene node updates down to GPU command submission.

For details on how the `RenderingServer` API is organized and what it manages (cameras, instances, environments, etc.), see [RenderingServer](#7.1). For the low-level GPU command abstraction and driver implementations, see [RenderingDevice & Drivers](#7.2). For the specific forward rendering pipelines, see [Scene Rendering Pipelines](#7.3). For shader compilation, see [Shader Language & Compiler](#7.4). For the OpenGL compatibility backend, see [GLES3 Backend](#7.5). For display and window management, see [Display Server](#7.6). For environment and post-processing effects, see [Environment & Post-Processing](#7.7).

---

## System Overview

Godot's rendering system is organized into four tiers:

| Tier | Role | Key Classes |
|---|---|---|
| Public API | Scene-facing interface | `RenderingServer`, `RenderingServerDefault` |
| Scene Backend | Culling, viewport management | `RendererSceneCull`, `RendererViewport`, `RendererCanvasCull` |
| Pipeline | 3D scene rendering algorithms | `RenderForwardClustered`, `RenderForwardMobile` |
| GPU Abstraction | Cross-API GPU commands | `RenderingDevice`, `RenderingDeviceDriver`, `RenderingDeviceGraph` |

**Architecture Diagram: Rendering System Layers**

```mermaid
graph TD
    SceneTree["SceneTree / Viewport"] --> RS["RenderingServer (abstract)"]
    RS --> RSD["RenderingServerDefault"]
    RSD --> RV["RendererViewport"]
    RSD --> RCC["RendererCanvasCull"]
    RSD --> RSC["RendererSceneCull"]
    RV --> RSC
    RV --> RCC
    RSC --> RSR["RendererSceneRender (abstract)"]
    RSR --> RSRRD["RendererSceneRenderRD"]
    RSRRD --> RFC["RenderForwardClustered"]
    RSRRD --> RFM["RenderForwardMobile"]
    RFC --> RD["RenderingDevice"]
    RFM --> RD
    RCC --> RD
    RD --> RDG["RenderingDeviceGraph"]
    RDG --> RDD["RenderingDeviceDriver (abstract)"]
    RDD --> VK["RenderingDeviceDriverVulkan"]
    RDD --> D3D["RenderingDeviceDriverD3D12"]
    RDD --> MTL["RenderingDeviceDriverMetal"]
```

Sources: [servers/rendering/rendering_server_default.h:47-95](), [servers/rendering/renderer_viewport.h:1-50](), [servers/rendering/renderer_scene_cull.h:1-50](), [servers/rendering/renderer_rd/renderer_scene_render_rd.h:57-60](), [servers/rendering/rendering_device.h:61-70](), [servers/rendering/rendering_device_graph.h:1-50](), [servers/rendering/rendering_device_driver.h:1-50]()

---

## RenderingServer and Threading

`RenderingServer` (defined in `servers/rendering/rendering_server.h`) is the abstract singleton API for all rendering operations. The concrete implementation is `RenderingServerDefault` in [servers/rendering/rendering_server_default.h]().

### Thread Model

`RenderingServerDefault` can run on a dedicated render thread. It uses a `CommandQueueMT` to marshal calls from the main thread to the render thread.

- If `Thread::get_caller_id() == server_thread`, the call is executed inline [servers/rendering/rendering_server_default.h:139-144]().
- Otherwise, it is enqueued on `command_queue` and dispatched on the render thread [servers/rendering/rendering_server_default.h:145-154]().

The `call_on_render_thread(Callable)` method (exposed to scripting) allows user code to safely access `RenderingDevice` internals from the render thread [doc/classes/RenderingServer.xml:39-45](). Accessing internals from other threads results in errors via the `ERR_RENDER_THREAD_GUARD` macro [servers/rendering/rendering_device.cpp:55-58]().

**Thread dispatch flow:**

```mermaid
sequenceDiagram
    participant MT as "Main Thread"
    participant CQ as "CommandQueueMT"
    participant RT as "Render Thread (RenderingServerDefault)"
    participant RD as "RenderingDevice"
    MT->>CQ: "Push API call (e.g. instance_set_transform)"
    RT->>CQ: "_thread_loop() dequeues"
    RT->>RD: "Executes on render thread"
    RD->>RD: "ERR_RENDER_THREAD_GUARD check"
```

Sources: [servers/rendering/rendering_device.cpp:55-58](), [servers/rendering/rendering_server_default.h:80-120](), [doc/classes/RenderingServer.xml:39-45](), [servers/rendering/rendering_server_default.h:139-154]()

### RID-Based Resource Model

All rendering objects (meshes, textures, lights, materials, cameras, viewports, etc.) are identified by `RID` handles. Resources are created with `*_create()` functions that return an `RID` and freed with `free_rid()` [doc/classes/RenderingServer.xml:9-14](). The RID is an opaque pointer towards these objects.

---

## Viewport Rendering Pipeline

`RendererViewport` manages all active viewports. Each frame, `RenderingServerDefault::_draw()` calls into `RendererViewport::draw_viewports()` [servers/rendering/rendering_server_default.cpp:109](), which iterates viewports in topological order [servers/rendering/renderer_viewport.cpp:98-134]().

For each active viewport, `RendererViewport` dispatches:
- **2D rendering** via `RendererCanvasCull`.
- **3D rendering** via `RendererSceneCull::render_scene()` for 3D worlds.
- **XR rendering** via the `XRServer` interface when in XR mode [servers/rendering/renderer_viewport.cpp:48-51]().

3D render buffers are configured per-viewport by `_configure_3d_render_buffers()` [servers/rendering/renderer_viewport.cpp:136-155](). `RenderForwardClustered` manages multisampled textures for specialized passes like normal/roughness and voxel GI [servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp:51-85]().

**Per-frame viewport dispatch:**

```mermaid
flowchart TD
    A["RendererViewport::draw_viewports()"] --> B["_sort_active_viewports()"]
    B --> C{"For each Viewport"}
    C --> D["_draw_viewport(vp)"]
    D --> E{"has 3D scenario?"}
    E -- yes --> F["RendererSceneCull::render_scene()"]
    E -- no --> G["Skip 3D pass"]
    D --> H{"has 2D canvas?"}
    H -- yes --> I["RendererCanvasCull::render_canvas()"]
    H -- no --> J["Skip 2D pass"]
    F --> K["RendererSceneRender::render_scene()"]
    K --> L["RenderForwardClustered or RenderForwardMobile"]
```

Sources: [servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp:51-85](), [servers/rendering/renderer_scene_cull.cpp:83-145](), [servers/rendering/rendering_server_default.cpp:109](), [servers/rendering/renderer_viewport.cpp:98-155](), [servers/rendering/renderer_viewport.cpp:48-51]()

---

## Scene Culling: RendererSceneCull

`RendererSceneCull` (in [servers/rendering/renderer_scene_cull.h]()) is responsible for maintaining spatial partitions and performing frustum culling.

### Scenarios and Instances

A *scenario* is a visual representation of the world [doc/classes/RenderingServer.xml:11-13](). Each 3D instance must be associated with a scenario to be visible. The pairing mechanism establishes relationships, such as checking light cull masks against geometry layers [servers/rendering/renderer_scene_cull.cpp:186-190]().

### Culling Pass

During `render_scene()`, the spatial structure is queried against the camera frustum. Visible instances are sorted and passed to the scene renderer. In the GLES3 backend, `RasterizerSceneGLES3` allocates `GeometryInstanceGLES3` to track these pairings [drivers/gles3/rasterizer_scene_gles3.cpp:57-73]().

Sources: [drivers/gles3/rasterizer_scene_gles3.cpp:57-73](), [servers/rendering/renderer_scene_cull.h:31-100](), [servers/rendering/renderer_scene_cull.cpp:186-190](), [doc/classes/RenderingServer.xml:11-13]()

---

## RenderingDevice: GPU Abstraction

`RenderingDevice` (alias `RD`) in [servers/rendering/rendering_device.h]() is the cross-platform GPU API.

### Key Responsibilities

| Area | Description |
|---|---|
| Buffer management | Creation and synchronization of uniform and storage buffers [servers/rendering/rendering_device.h:31-45]() |
| Staging buffers | CPU↔GPU data transfer via staging buffer management [servers/rendering/rendering_device.cpp:31-50]() |
| Dependency Tracking | Automatic tracking of resource dependencies via the graph system [servers/rendering/rendering_device.cpp:132-153]() |
| Command Graph | Reordering commands and inserting barriers via `RenderingDeviceGraph` [servers/rendering/rendering_device.cpp:132-153]() |

### RenderingDeviceGraph

`RenderingDeviceGraph` (in [servers/rendering/rendering_device_graph.h]()) is an internal command recorder that:
- Reorders commands to improve performance (controlled by `RENDER_GRAPH_REORDER` [servers/rendering/rendering_device.cpp:141]()).
- Automatically inserts synchronization barriers.
- Supports secondary command buffers for parallel recording [servers/rendering/rendering_device.cpp:150-153]().

**RenderingDevice class relationships:**

```mermaid
classDiagram
    class RenderingDeviceCommons {
        +DataFormat
        +TextureType
    }
    class RenderingDevice {
        +singleton: RenderingDevice
        +driver: RenderingDeviceDriver
        +dependency_map: HashMap
        +upload_staging_buffers: StagingBuffers
        +_add_dependency(RID, RID)
    }
    class RenderingDeviceGraph {
        +add_draw_list_begin()
        +add_compute_list_dispatch()
        +execute()
    }
    class RenderingDeviceDriver {
        <<abstract>>
        +buffer_create()
        +texture_create()
        +shader_create_from_bytecode()
    }
    RenderingDeviceCommons <|-- RenderingDevice
    RenderingDevice *-- RenderingDeviceGraph
    RenderingDevice *-- RenderingDeviceDriver
    RenderingDeviceDriver <|-- RenderingDeviceDriverVulkan
    RenderingDeviceDriver <|-- RenderingDeviceDriverD3D12
    RenderingDeviceDriver <|-- RenderingDeviceDriverMetal
```

Sources: [servers/rendering/rendering_device.cpp:132-153](), [servers/rendering/rendering_device.h:31-100](), [servers/rendering/rendering_device_graph.h:1-50]()

---

## Driver Implementations

The `RenderingDeviceDriver` abstract class is implemented for each supported graphics API. Each driver maps `RenderingDevice`'s API-agnostic types to the native API. For example, vendor names are decoded from driver-specific enums [servers/rendering/rendering_device.cpp:63-84]().

| Driver Class | File | API |
|---|---|---|
| `RenderingDeviceDriverVulkan` | `drivers/vulkan/rendering_device_driver_vulkan.cpp` | Vulkan |
| `RenderingDeviceDriverD3D12` | `drivers/d3d12/rendering_device_driver_d3d12.cpp` | Direct3D 12 |
| `RenderingDeviceDriverMetal` | `drivers/metal/rendering_device_driver_metal.h` | Metal |

Sources: [servers/rendering/rendering_device.cpp:63-84](), [drivers/vulkan/rendering_device_driver_vulkan.cpp:1-50](), [drivers/d3d12/rendering_device_driver_d3d12.cpp:1-50]()

---

## Rendering Pipelines

Two pipelines are available for the `RenderingDevice`-based backend, inheriting from `RendererSceneRenderRD`.

### RenderForwardClustered

Designed for desktop targets. Features:
- **Clustered lighting**: Lights, decals, and reflection probes are binned into clusters.
- **MSAA Support**: Explicit management of multisampled textures for specular and normal/roughness passes [servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp:51-73]().
- **Temporal Upscaling**: Integration with FSR2 and MetalFX temporal effects [servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp:87-110]().

### RenderForwardMobile

Designed for mobile GPUs. Key differences:
- **Forward ID Mapping**: Allocates and maps IDs for lights and decals to be used in push constants [servers/rendering/renderer_rd/forward_mobile/render_forward_mobile.cpp:53-81]().
- **Push Constant Indices**: Fills instance data with indices for omni lights, spot lights, and reflection probes to be processed in a single pass [servers/rendering/renderer_rd/forward_mobile/render_forward_mobile.cpp:83-145]().

Sources: [servers/rendering/renderer_rd/forward_clustered/render_forward_clustered.cpp:51-110](), [servers/rendering/renderer_rd/forward_mobile/render_forward_mobile.cpp:53-145]()

---

## GLES3 / Compatibility Backend

A separate `RasterizerGLES3` path exists for the `gl_compatibility` rendering method. This backend uses OpenGL ES 3 and does not use `RenderingDevice`. It handles 3D geometry via `RasterizerSceneGLES3` [drivers/gles3/rasterizer_scene_gles3.cpp:57-73]() using GLSL-based shaders [drivers/gles3/shaders/scene.glsl:4-43](). The `RasterizerGLES3` class itself orchestrates the various GLES3-specific storage and effect classes [drivers/gles3/rasterizer_gles3.h:65-80]().

For 2D, `RasterizerCanvasGLES3` manages the rendering of canvas items, including the allocation of instance data buffers [drivers/gles3/rasterizer_canvas_gles3.cpp:108-140]().

Sources: [drivers/gles3/rasterizer_scene_gles3.cpp:57-73](), [drivers/gles3/shaders/scene.glsl:4-43](), [drivers/gles3/rasterizer_canvas_gles3.cpp:108-140](), [drivers/gles3/rasterizer_gles3.h:65-80]()

---

## RenderingServer API Surface Summary

The `RenderingServer` API groups methods by object type. All methods use `RID` handles.

| Prefix | Object Type | Examples |
|---|---|---|
| `texture_*` | GPU textures | `texture_2d_create` |
| `mesh_*` | Mesh geometry | `mesh_create` |
| `instance_*` | Scene instances | `instance_set_base`, `instance_set_scenario` |
| `camera_*` | Cameras | `camera_set_perspective`, `camera_set_transform` [servers/rendering/renderer_scene_cull.cpp:90-123]() |
| `material_*` | Materials | `material_set_next_pass`, `material_set_render_priority` [scene/resources/material.cpp:45-79]() |
| `sky_*` | Sky rendering | `sky_set_material`, `sky_bake_panorama` [servers/rendering/renderer_rd/renderer_scene_render_rd.cpp:73-79]() |

Sources: [scene/resources/material.cpp:45-79](), [servers/rendering/renderer_rd/renderer_scene_render_rd.cpp:73-89](), [servers/rendering/renderer_scene_cull.cpp:90-123]()

---

## Key Singletons and Globals

The `RSG` (RenderingServerGlobals) namespace provides accessors to the active sub-systems:

| Symbol | Type | Role |
|---|---|---|
| `RSG::rasterizer` | `RendererCompositor*` | Active compositor/backend |
| `RD::get_singleton()` | `RenderingDevice*` | Global GPU device |
| `RSG::utilities` | `RendererUtilities*` | General rendering helpers [drivers/gles3/rasterizer_scene_gles3.cpp:58-59]() |

Sources: [drivers/gles3/rasterizer_scene_gles3.cpp:58-59](), [servers/rendering/renderer_rd/forward_mobile/render_forward_mobile.cpp:84-85]()

---

