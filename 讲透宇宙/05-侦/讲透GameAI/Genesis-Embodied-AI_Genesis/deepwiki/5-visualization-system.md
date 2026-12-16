<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 5 Visualization System · fetched 2026-11-12 -->

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/ext/pyrender/offscreen.py
- genesis/ext/pyrender/renderer.py
- genesis/ext/pyrender/viewer.py
- genesis/options/vis.py
- genesis/vis/rasterizer.py
- genesis/vis/rasterizer_context.py
- genesis/vis/viewer.py
- genesis/vis/visualizer.py

</details>



The purpose of the Visualization System is to provide comprehensive rendering capabilities for Genesis simulations, bridging physics states with visual representations. It supports real-time interactive viewing, offscreen camera sensors, segmentation masks, and multiple rendering backends.

For details on visualization architecture and pyrender scene graphs, see [Visualization Architecture](#5.1). For rendering backends, see [Rendering Backends](#5.2). For interactive controls and plugins, see [Interactive Viewer](#5.3). For camera sensors and offscreen capture, see [Camera System](#5.4). For visual materials and surface configurations, see [Visual Materials and Surfaces](#5.5).

---

## System Architecture

The visualization system follows a layered architecture where the `Visualizer` class (`genesis.vis.visualizer.Visualizer`) orchestrates multiple components: an optional interactive `Viewer` (`genesis.vis.viewer.Viewer`), a `RasterizerContext` (`genesis.vis.rasterizer_context.RasterizerContext`) for managing visual state, and rendering backends [genesis/vis/visualizer.py:31-107]().

Diagram: Visualization Component Architecture
```mermaid
graph TB
    Scene["Scene<br/>(genesis.engine.scene.Scene)"]
    Visualizer["Visualizer<br/>(genesis.vis.visualizer.Visualizer)"]
    
    subgraph "Interactive Display"
        Viewer["Viewer<br/>(genesis.vis.viewer.Viewer)"]
        PyRenderViewer["pyrender.Viewer<br/>(genesis.ext.pyrender.viewer.Viewer)"]
    end
    
    subgraph "Visual State Management"
        RasterizerContext["RasterizerContext<br/>(genesis.vis.rasterizer_context.RasterizerContext)"]
        PyRenderScene["pyrender.Scene<br/>(genesis.ext.pyrender.scene.Scene)"]
        JITRenderer["JITRenderer<br/>(genesis.ext.pyrender.jit_render.JITRenderer)"]
    end
    
    subgraph "Rendering Backends"
        Rasterizer["Rasterizer<br/>(genesis.vis.rasterizer.Rasterizer)"]
        RayTracer["RayTracer<br/>(genesis.vis.raytracer.Raytracer)"]
        BatchRenderer["BatchRenderer<br/>(genesis.vis.batch_renderer.BatchRenderer)"]
    end
    
    subgraph "Output Generation"
        Camera["Camera<br/>(genesis.vis.camera.Camera)"]
        OffscreenRenderer["OffscreenRenderer<br/>(genesis.ext.pyrender.offscreen.OffscreenRenderer)"]
        PyRenderRenderer["pyrender.Renderer<br/>(genesis.ext.pyrender.renderer.Renderer)"]
    end
    
    Scene --> Visualizer
    Visualizer --> Viewer
    Visualizer --> RasterizerContext
    Visualizer --> Rasterizer
    Visualizer --> RayTracer
    Visualizer --> BatchRenderer
    
    Viewer --> PyRenderViewer
    PyRenderViewer --> PyRenderRenderer
    
    RasterizerContext --> PyRenderScene
    RasterizerContext --> JITRenderer
    
    Rasterizer --> OffscreenRenderer
    Rasterizer --> PyRenderRenderer
    
    Camera --> Rasterizer
    Camera --> RayTracer
    Camera --> BatchRenderer
    
    PyRenderScene -.shared by.-> PyRenderViewer
    PyRenderScene -.shared by.-> Rasterizer
```
Sources: [genesis/vis/visualizer.py:26-107](), [genesis/vis/viewer.py:40-147](), [genesis/vis/rasterizer_context.py:97-173](), [genesis/ext/pyrender/viewer.py:57-152]()

---

## Visualization Architecture

The core of the rendering state is managed by `RasterizerContext` (`genesis.vis.rasterizer_context.RasterizerContext`), which maintains node registries for static geometry, dynamic frames, rigid bodies, and coordinate gizmos [genesis/vis/rasterizer_context.py:97-135](). It interfaces with `JITRenderer` (`genesis.ext.pyrender.jit_render.JITRenderer`) to batch-update object transforms directly on the GPU [genesis/vis/rasterizer_context.py:174]().

Diagram: Code Entity Mapping for Visualization Pipeline
```mermaid
graph LR
    VisOptions["VisOptions<br/>(genesis.options.vis.VisOptions)"] --> Visualizer["Visualizer<br/>(genesis.vis.visualizer.Visualizer)"]
    Visualizer --> RC["RasterizerContext<br/>(genesis.vis.rasterizer_context.RasterizerContext)"]
    RC --> JIT["JITRenderer<br/>(genesis.ext.pyrender.jit_render.JITRenderer)"]
    JIT --> ProgCache["ShaderProgramCache<br/>(genesis.ext.pyrender.shader_program.ShaderProgramCache)"]
    RC --> TrackedNodes["TrackedNodeList<br/>(genesis.vis.rasterizer_context.TrackedNodeList)"]
```
Sources: [genesis/vis/rasterizer_context.py:39-109](), [genesis/vis/visualizer.py:32-53]()

For details on node graphs, transform hierarchies, and the visualizer orchestration loop, see [Visualization Architecture](#5.1).

Sources: [genesis/vis/rasterizer_context.py:97-174](), [genesis/vis/visualizer.py:26-107]()

---

## Rendering Backends

Genesis integrates multiple rendering backends tailored for different simulation workflows:
- **Rasterizer**: Powered by OpenGL and `pyrender`, used for real-time interactive viewing and fast offscreen depth/segmentation passes [genesis/vis/rasterizer.py:25-54]().
- **RayTracer**: Powered by `LuisaRender` / `Nyx` for high-fidelity path tracing and photorealistic image generation [genesis/vis/visualizer.py:101-104]().
- **BatchRenderer**: Powered by `Madrona` for high-throughput parallel rendering across thousands of simultaneous environments [genesis/vis/visualizer.py:97-100]().

For a detailed breakdown of platform contexts, shader caches, and comparative benchmarks, see [Rendering Backends](#5.2).

Sources: [genesis/vis/rasterizer.py:25-54](), [genesis/vis/visualizer.py:97-104]()

---

## Interactive Viewer

The interactive viewer is built on `pyglet` and `pyrender` (`genesis.vis.viewer.Viewer`), providing real-time camera manipulation, mouse picking, tracking modes, and customizable UI overlays (`ImGuiOverlayPlugin`) [genesis/vis/viewer.py:40-58](). It synchronizes rendering across worker threads using `ViewerLock` [genesis/vis/viewer.py:29-38]() and paces simulation steps against wall-clock real time via `Rate` [genesis/vis/viewer.py:85]().

For full details on trackball controls, keybindings, and runtime plugins, see [Interactive Viewer](#5.3).

Sources: [genesis/vis/viewer.py:29-88]()

---

## Camera System

The `Camera` class (`genesis.vis.camera.Camera`) enables multi-sensor rendering from arbitrary viewpoints within environments. It supports offscreen image export in multiple modalities including RGB, linear depth, surface normals, and instance segmentation masks [genesis/vis/rasterizer.py:69-149]().

For instructions on configuring intrinsics/extrinsics, offscreen rendering, and image export formats, see [Camera System](#5.4).

Sources: [genesis/vis/rasterizer.py:69-149](), [genesis/vis/visualizer.py:135-159]()

---

## Visual Materials and Surfaces

Visual appearances are defined through the Surface system and material properties (such as PBR metallic-roughness parameters, textures, and simple material flags). These properties are parsed during asset loading and mapped into the pyrender material definitions [genesis/ext/pyrender/material.py:1-30]().

For details on texture maps, shader attributes, and surface configuration options, see [Visual Materials and Surfaces](#5.5).

Sources: [genesis/ext/pyrender/material.py:1-30]()

---

