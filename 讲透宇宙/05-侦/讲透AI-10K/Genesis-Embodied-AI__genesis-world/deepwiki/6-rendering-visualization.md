<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 6 Rendering & Visualization · fetched 2026-11-19 -->

# Rendering & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rigid/single_franka_batch_render.py](examples/rigid/single_franka_batch_render.py)
- [genesis/ext/pyrender/offscreen.py](genesis/ext/pyrender/offscreen.py)
- [genesis/ext/pyrender/renderer.py](genesis/ext/pyrender/renderer.py)
- [genesis/ext/pyrender/viewer.py](genesis/ext/pyrender/viewer.py)
- [genesis/options/vis.py](genesis/options/vis.py)
- [genesis/vis/batch_renderer.py](genesis/vis/batch_renderer.py)
- [genesis/vis/camera.py](genesis/vis/camera.py)
- [genesis/vis/rasterizer.py](genesis/vis/rasterizer.py)
- [genesis/vis/rasterizer_context.py](genesis/vis/rasterizer_context.py)
- [genesis/vis/raytracer.py](genesis/vis/raytracer.py)
- [genesis/vis/viewer.py](genesis/vis/viewer.py)
- [genesis/vis/visualizer.py](genesis/vis/visualizer.py)

</details>



Genesis features a multi-backend rendering architecture designed to support both high-speed interactive visualization and photorealistic data generation. The system is managed by the `Visualizer` class, which orchestrates various rendering backends and the interactive viewer.

### Architecture Overview

The rendering system is decoupled from the physics solvers, allowing the same simulation state to be visualized through different backends. The `Visualizer` acts as the central manager for these subsystems [genesis/vis/visualizer.py:26-41]().

#### System Components
- **Visualizer**: Manages the lifecycle of the viewer and all renderers [genesis/vis/visualizer.py:26-31]().
- **RasterizerContext**: The bridge between simulation entities (Rigid, MPM, SPH, etc.) and rendering primitives. It maintains the scene graph and maps simulation state to `pyrender` nodes [genesis/vis/rasterizer_context.py:77-118]().
- **Viewer**: A Pyglet-based interactive window for real-time monitoring, supporting both main-thread and threaded execution [genesis/vis/viewer.py:40-78]().
- **Renderers**: Specific backends including a Numba-accelerated Rasterizer, a LuisaRender-based Ray Tracer, and a Madrona-based Batch Renderer [genesis/vis/visualizer.py:94-108]().

### Rendering Pipeline Logic

The following diagram illustrates how simulation entities are transformed into visual frames across different backends, bridging natural language concepts to concrete code entities.

**Entity to Visual Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation Scene"]
        B["Interactive Window"]
        C["Camera Sensor"]
    end

    subgraph "Code Entity Space"
        A --> Scene["gs.Scene"]
        Scene --> Viz["gs.vis.Visualizer"]
        Viz --> RCtx["gs.vis.RasterizerContext"]
        
        RCtx --> |"Maps Entities to Nodes"| JIT["gs.ext.pyrender.jit_render.JITRenderer"]
        JIT --> |"Numba Kernels"| GL["OpenGL Primitives"]
        
        B --> View["gs.vis.Viewer"]
        View --> |"Uses"| RCtx
        
        C --> Cam["gs.vis.Camera"]
        Cam --> |"Dispatches to"| RBackend["Renderer Backend"]
        
        RBackend --> Rast["gs.vis.Rasterizer"]
        RBackend --> RT["gs.vis.Raytracer"]
        RBackend --> Batch["gs.vis.BatchRenderer"]
    end
```
Sources: [genesis/vis/visualizer.py:26-107](), [genesis/vis/rasterizer_context.py:135-175](), [genesis/vis/camera.py:148-163](), [genesis/vis/rasterizer_context.py:170-175]()

---

### Interactive Viewer & Rasterizer

The **Interactive Viewer** provides a real-time interface for observing simulations. It is built on top of `pyglet` and uses a custom **Rasterizer** backend. Key features include JIT-accelerated draw calls via `JITRenderer`, Physically Based Rendering (PBR) forward shading with shadow maps, platform contexts (EGL, CGL, OSMesa), and interactive debug overlays.

For details on configuration, platform contexts, and OpenGL internals, see [Interactive Viewer & Rasterizer](#6.1).

Sources: [genesis/ext/pyrender/viewer.py:70-182](), [genesis/vis/rasterizer_context.py:97-150](), [genesis/vis/viewer.py:40-150]().

---

### Camera, Ray Tracer & Batch Renderer

For high-quality data generation or massive parallel rendering, Genesis provides specialized backends:
- **Ray Tracer**: Powered by `LuisaRender` (`Raytracer`), supporting path tracing, complex materials, and emission maps [genesis/vis/visualizer.py:100-105]().
- **Batch Renderer**: Powered by `Madrona` (`BatchRenderer`), designed for reinforcement learning with thousands of parallel environments [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/visualizer.py:98-101]().
- **Camera API**: Unified camera model (`Camera`) supporting pinhole, thinlens, and fisheye projections, as well as asynchronous frame export via `FrameImageExporter` [genesis/vis/camera.py:19-145](), [examples/rigid/single_franka_batch_render.py:104-106]().

For details on the RayTracer's LuisaRender integration, Madrona batch rendering, segmentation levels, and camera models, see [Camera, Ray Tracer & Batch Renderer](#6.2).

Sources: [genesis/vis/camera.py:19-145](), [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/raytracer.py:123-188]().

---

### System Initialization Flow

The `Visualizer` is initialized during `gs.Scene.build()`. It selects the appropriate backend based on the `RendererOptions` provided and prepares the shared `RasterizerContext`.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant Scene as gs.Scene
    participant Viz as gs.vis.Visualizer
    participant RCtx as gs.vis.RasterizerContext
    participant Rend as Renderer

    Scene->>Viz: build()
    Viz->>RCtx: build(scene)
    RCtx->>RCtx: init_meshes()
    RCtx->>RCtx: update_visual_states()
    Viz->>Rend: build()
    Note over Rend: Compiles Shaders / JIT Kernels / GPU Buffers
    Viz->>Viz: reset()
    Viz->>RCtx: reset()
```
Sources: [genesis/vis/visualizer.py:174-177](), [genesis/vis/rasterizer_context.py:138-175](), [genesis/vis/rasterizer_context.py:162-164]()

### Configuration Summary

| Option Class | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `ViewerOptions` | Interactive Window | `res`, `refresh_rate`, `camera_pos`, `enable_gui` |
| `VisOptions` | Global Visuals | `shadow`, `plane_reflection`, `background_color`, `segmentation_level` |
| `RayTracer` | Path Tracing | Configuration handled via `gs.renderers.RayTracer` |
| `BatchRenderer` | RL Parallel Rendering | Managed via `MadronaBatchRendererAdapter` |

Sources: [genesis/options/vis.py:22-83](), [genesis/options/vis.py:131-147](), [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/visualizer.py:96-106]().

---

