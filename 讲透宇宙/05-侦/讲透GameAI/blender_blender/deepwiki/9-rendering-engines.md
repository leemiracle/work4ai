<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 9 Rendering Engines · fetched 2026-11-12 -->

# Rendering Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- intern/cycles/blender/addon/engine.py
- intern/cycles/blender/addon/properties.py
- intern/cycles/blender/addon/ui.py
- intern/cycles/device/denoise.cpp
- intern/cycles/device/denoise.h
- intern/cycles/integrator/denoiser.cpp
- intern/cycles/integrator/denoiser.h
- intern/cycles/integrator/denoiser_dlss.cpp
- intern/cycles/integrator/denoiser_gpu.cpp
- intern/cycles/integrator/denoiser_gpu.h
- intern/cycles/integrator/denoiser_oidn.cpp
- intern/cycles/integrator/denoiser_oidn.h
- intern/cycles/integrator/denoiser_oidn_gpu.cpp
- intern/cycles/integrator/denoiser_oidn_gpu.h
- intern/cycles/integrator/denoiser_optix.cpp
- intern/cycles/integrator/denoiser_optix.h
- intern/cycles/integrator/pass_accessor_gpu.cpp
- intern/cycles/integrator/path_trace.cpp
- intern/cycles/integrator/path_trace_work_gpu.cpp
- intern/cycles/integrator/path_trace_work_gpu.h
- intern/cycles/integrator/render_scheduler.cpp
- intern/cycles/integrator/render_scheduler.h
- intern/cycles/kernel/data_template.h
- intern/cycles/kernel/device/gpu/kernel.h
- intern/cycles/kernel/features.h
- intern/cycles/kernel/film/data_passes.h
- intern/cycles/kernel/film/denoising_passes.h
- intern/cycles/kernel/types.h
- intern/cycles/scene/film.cpp
- intern/cycles/scene/integrator.cpp
- intern/cycles/scene/integrator.h
- intern/cycles/scene/light.cpp
- intern/cycles/scene/light.h
- intern/cycles/scene/pass.cpp
- intern/cycles/scene/scene.cpp
- intern/cycles/scene/scene.h
- scripts/startup/bl_ui/space_outliner.py
- source/blender/blenloader/intern/versioning_503.cc
- source/blender/editors/include/ED_node_c.hh
- source/blender/editors/object/object_relations.cc
- source/blender/editors/render/render_internal.cc
- source/blender/editors/space_image/space_image.cc
- source/blender/editors/space_node/CMakeLists.txt
- source/blender/editors/space_node/node_compositor_job.cc
- source/blender/editors/space_node/node_draw.cc
- source/blender/editors/space_node/node_edit.cc
- source/blender/editors/space_node/node_gizmo.cc
- source/blender/editors/space_node/space_node.cc
- source/blender/freestyle/intern/blender_interface/FRS_freestyle.cpp
- source/blender/freestyle/intern/system/RenderMonitor.h
- source/blender/geometry/intern/add_curves_on_mesh.cc
- source/blender/makesdna/DNA_space_enums.h
- source/blender/makesdna/DNA_space_types.h
- source/blender/makesrna/intern/rna_space.cc
- source/blender/nodes/NOD_compositor_gizmos.hh
- source/blender/nodes/intern/compositor_gizmos.cc
- source/blender/render/RE_compositor.hh
- source/blender/render/RE_pipeline.h
- source/blender/render/intern/pipeline.cc
- source/blender/render/intern/pipeline.hh
- source/blender/render/intern/render_types.cc
- source/blender/render/intern/render_types.h
- tests/files/render/integrator/underwater_caustics.blend

</details>



Blender features multiple rendering subsystems designed for different use cases: **Cycles** for physically-based path tracing, **EEVEE** for real-time GPU-accelerated rendering, and the **Compositor** for post-processing and image manipulation. These engines integrate into the Blender core through the draw manager and the render pipeline, consuming data synchronized from the Depsgraph.

### Engine Integration Architecture

Render engines in Blender are managed via a unified interface that abstracts the underlying implementation from the UI and scene data. Engines are typically registered and called through the `DRW` (Draw Manager) for viewport display or the `RE` (Render Engine) API for final frame output. The `RE_pipeline` manages the lifecycle of a render, from initialization to file saving [source/blender/render/intern/pipeline.cc:110-131]().

The following diagram illustrates how different engines interface with the core data and the GPU:

**Diagram: "RenderEngineDataFlow"**
```mermaid
graph TD
    subgraph "CoreDataSpace"
        DNA["DNA_Scene_Data"]
        DEG["Depsgraph_DEG"]
    end

    subgraph "DrawManagerSpace"
        DRW_M["draw_manager.cc"]
        DRW_E["DRW_engine.hh"]
    end

    subgraph "EngineEntities"
        EEVEE["EEVEE_Engine"]
        CYC["Cycles_External_Engine"]
        COMP["Compositor_Engine"]
    end

    DNA --> DEG
    DEG -->|"Sync"| EEVEE
    DEG -->|"Sync"| CYC
    
    DRW_M --> DRW_E
    DRW_E --> EEVEE
    DRW_E -->|"RE_EXTERNAL"| CYC
    
    EEVEE -->|"RenderBuffers"| COMP
    CYC -->|"RenderPasses"| COMP
    
    COMP -->|"FinalPixels"| GPU["GPU_Texture / ImBuf"]
```
Sources: [source/blender/render/intern/compositor.cc:27-29](), [source/blender/draw/engines/compositor/compositor_engine.cc:25-27]()

---

### Cycles Render Engine

Cycles is Blender's production-grade path tracer. It operates by synchronizing Blender's internal data into its own internal scene graph. It supports multiple hardware backends including CUDA, OptiX, HIP, Metal, and OneAPI [intern/cycles/blender/addon/properties.py:174-181]().

*   **Synchronization:** Cycles monitors the Depsgraph for updates, mapping Blender IDs to Cycles internal nodes using dedicated mapping structures. It handles complex updates for geometry, materials, and lights based on recalc flags.
*   **Object and Geometry Mapping:** Objects are synchronized by evaluating modifiers, determining if geometry changes or transform updates require re-dicing for adaptive subdivision.
*   **Kernel and Integration:** The rendering kernel handles path tracing, volume integration, and SVM (Shader Virtual Machine) evaluation. It uses specialized sampling patterns like Sobol-Burley and Blue Noise.

**Diagram: "CyclesSceneEntityMapping"**
```mermaid
graph LR
    subgraph "Blender_Entities"
        B_OB["blender::Object"]
        B_ME["blender::Mesh"]
        B_MA["blender::Material"]
    end

    subgraph "Cycles_BlenderSync"
        S_MAP["BlenderSync::object_map"]
        G_MAP["BlenderSync::geometry_map"]
        SH_MAP["BlenderSync::shader_map"]
    end

    subgraph "Cycles_Internal_Scene"
        C_OBJ["ccl::Object"]
        C_GEO["ccl::Geometry"]
        C_SHA["ccl::Shader"]
    end

    B_OB --> S_MAP
    B_ME --> G_MAP
    B_MA --> SH_MAP

    S_MAP -->|"sync_object"| C_OBJ
    G_MAP -->|"sync_mesh"| C_GEO
    SH_MAP -->|"sync_shader"| C_SHA
```
Sources: [intern/cycles/blender/sync.cpp:62-66](), [intern/cycles/blender/sync.cpp:148-160]()

For details, see [Cycles Render Engine](#9.1).

---

### EEVEE Real-time Renderer

EEVEE is a high-quality real-time renderer built on top of Blender's GPU abstraction layer. It is integrated as a draw engine within the `DRW` module.

*   **Architecture:** EEVEE uses a deferred shading approach, managing complex effects through specialized shader modules.
*   **Viewport Integration:** In the 3D Viewport, EEVEE provides immediate feedback by utilizing the `GPU` module's backends, handling geometry extraction and batching for GPU rendering.
*   **Compositor Interaction:** EEVEE can output its render buffers directly to the Viewport Compositor for real-time post-processing.

Sources: [source/blender/editors/space_image/space_image.cc:61-62]()

---

### Compositor

The Compositor is responsible for post-processing render passes. It supports a GPU-accelerated backend for real-time compositing in the 3D Viewport and a CPU-based path for final renders [source/blender/render/intern/pipeline.cc:49-50]().

*   **Result System:** Data is passed between operations using result containers that abstract storage as either a GPU texture or a CPU buffer. Results are reference counted and support implicit sharing to avoid unnecessary copies.
*   **Context Management:** Execution contexts manage the lifecycle of cached GPU and CPU passes, ensuring proper resource cleanup.
*   **Domain and Realization:** Domain management defines the resolution and transformation of the compositing space, handling scaling and transforming inputs to match target domains.
*   **Sequencer Integration:** The compositor is integrated as a modifier for the Video Sequence Editor (VSE), allowing node-based effects on video strips.

**Diagram: "CompositorExecutionLogic"**
```mermaid
graph TD
    subgraph "Execution_Core"
        C_CTX["blender::render::Context"]
        C_DRW["blender::draw::compositor_engine::Context"]
    end

    subgraph "Operations"
        SH_OP["ShaderOperation"]
        RL_OP["RealizeOnDomainOperation"]
        GRP_OP["NodeGroupOperation"]
    end

    subgraph "Data_Storage"
        C_RES["blender::compositor::Result"]
        GPU_TX["gpu::Texture"]
        CPU_BUF["ImBuf_GSpan"]
    end

    C_CTX --> GRP_OP
    C_DRW --> SH_OP
    
    SH_OP -->|"bind_as_texture"| C_RES
    GRP_OP -->|"write_output"| C_RES
    
    C_RES -->|"use_gpu"| GPU_TX
    C_RES -->|"cpu_data"| CPU_BUF
```
Sources: [source/blender/render/intern/pipeline.cc:49-50](), [source/blender/editors/space_node/space_node.cc:32-33]()

For details, see [Compositor](#9.2).

---

### Integration with Scene Data Pipeline

Rendering engines interact with the rest of Blender primarily through the **Depsgraph** and the **Render Pipeline**.

1.  **Data Acquisition:** Engines receive updates when the Depsgraph notifies them of ID changes.
2.  **Pass Management:** Render results are organized into layers and passes for node socket mapping.
3.  **Output Processing:** Final output is handled by nodes that substitute path templates and manage image format settings [source/blender/render/intern/pipeline.cc:107-108]().

**Code Entity Mapping**
| System | Code Identifier | Description |
| :--- | :--- | :--- |
| **Cycles Sync** | `BlenderSync` | Bridges Blender DNA/Depsgraph to Cycles Scene |
| **Compositor Context** | `BKE_compositor` | Manages compositor execution and pass caching [source/blender/render/intern/pipeline.cc:49-50]() |
| **Path Templates** | `bke::path_templates` | Substitutes variables in output file paths [source/blender/render/intern/pipeline.cc:107-108]() |

Sources: [source/blender/render/intern/pipeline.cc:49-50](), [source/blender/render/intern/pipeline.cc:107-108]()

---

