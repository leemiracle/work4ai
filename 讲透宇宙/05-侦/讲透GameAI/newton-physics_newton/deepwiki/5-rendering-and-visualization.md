<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 5 Rendering and Visualization · fetched 2026-11-12 -->

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/aws_gpu_tests.yml
- changelog/+rtx-dependency-update-7e3ac901.fixed.md
- changelog/977.changed.md
- docs/guide/visualization.rst
- newton/_src/viewer/viewer.py
- newton/_src/viewer/viewer_rtx.py
- newton/_src/viewer/viewer_usd.py
- newton/tests/test_viewer_rtx.py
- newton/tests/test_viewer_usd.py

</details>



Newton provides a unified visualization and rendering architecture centered around the `ViewerBase` abstract class [newton/_src/viewer/viewer.py:125](). This system supports diverse backends ranging from real-time interactive OpenGL windows to headless file recording, USD scene export, and web-based viewers. All viewers share a common API for managing models, logging simulation states, and rendering geometric primitives, shapes, contacts, and custom meshes.

For a comprehensive overview of the viewer system architecture, see the high-level description below, and refer to the child pages for implementation specifics:
- [ViewerGL - Interactive OpenGL Viewer](#5.1) — Real-time OpenGL viewer including camera controls, picking, UI overlays, plotting, and rendering features.
- [Alternative Viewer Backends](#5.2) — Backends including `ViewerRTX`, `ViewerRerun`, `ViewerUSD`, `ViewerViser`, `ViewerFile`, and `ViewerNull`.
- [Viewer Architecture and Implementation](#5.3) — Viewer internals including layers, shape batching, instancing, picking/raycasting, and multi-world offsetting.

**Viewer System Architecture**
```mermaid
graph TB
    subgraph "ViewerBase Abstract Interface [newton/_src/viewer/viewer.py]"
        set_model["set_model(model)"]
        begin_frame["begin_frame(time)"]
        log_state["log_state(state)"]
        log_mesh["log_mesh(name, points, indices)"]
        log_instances["log_instances(name, mesh, xforms)"]
        log_lines["log_lines(name, starts, ends)"]
        log_points["log_points(name, points, radii)"]
        end_frame["end_frame()"]
    end
    
    subgraph "Concrete Viewer Implementations"
        ViewerGL["ViewerGL [newton/_src/viewer/viewer_gl.py]<br/>Interactive OpenGL"]
        ViewerRTX["ViewerRTX [newton/_src/viewer/viewer_rtx.py]<br/>Path-traced RTX"]
        ViewerUSD["ViewerUSD [newton/_src/viewer/viewer_usd.py]<br/>USD File Export"]
    end
    
    subgraph "Physics Data Sources"
        Model["newton.Model"]
        State["newton.State"]
    end
    
    ViewerGL -.implements.-> set_model
    ViewerRTX -.implements.-> set_model
    ViewerUSD -.implements.-> set_model
    
    Model --> set_model
    State --> log_state
```
Sources: [newton/_src/viewer/viewer.py:125-175](), [newton/_src/viewer/viewer_gl.py:198-207](), [newton/_src/viewer/viewer_rtx.py:140-160](), [newton/_src/viewer/viewer_usd.py:77-115]()

---

## Common Viewer Workflow

All concrete viewer implementations follow a standardized lifecycle consisting of initialization, per-frame state logging, and cleanup.

**Viewer Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant Viewer as ViewerBase [newton/_src/viewer/viewer.py]
    participant Model as newton.Model
    participant State as newton.State
    
    User->>Viewer: viewer.set_model(model)
    Viewer->>Viewer: clear_model() & initialize layers
    
    loop Simulation Loop
        User->>Viewer: viewer.begin_frame(time)
        User->>Viewer: viewer.log_state(state)
        Viewer->>Viewer: Update body transforms & render shapes
        User->>Viewer: viewer.end_frame()
    end
    
    User->>Viewer: viewer.close()
    Viewer->>Viewer: Release window/file resources
```
Sources: [newton/_src/viewer/viewer.py:125-175](), [docs/guide/visualization.rst:90-101]()

### 1. Initialization and Model Setup
The viewer is instantiated with backend-specific configuration options (such as window dimensions, frame rates, or output paths) [newton/_src/viewer/viewer_usd.py:90-115](). Calling `set_model(model)` registers the physics model, allocates rendering buffers, sets up shape instance batches, and initializes rendering layers [newton/_src/viewer/viewer.py:125-165]().

### 2. Per-Frame Logging
During the simulation loop, each frame begins with `begin_frame(time)` to update timestamps and reset transient visual markers [newton/_src/viewer/viewer.py:128](). `log_state(state)` evaluates body poses, particle positions, and shape transforms on the GPU, transmitting updated data to the underlying graphics engine or file stream. Frames conclude with `end_frame()` [docs/guide/visualization.rst:95]().

### 3. Cleanup and Teardown
When simulation terminates, calling `close()` or letting the viewer go out of scope flushes active recordings, saves output files (e.g., USD or JSON state logs), and destroys window contexts or GPU handles.

Sources: [newton/_src/viewer/viewer.py:125-175](), [newton/_src/viewer/viewer_usd.py:90-115](), [docs/guide/visualization.rst:90-101]()

---

## Viewer Backends Overview

Newton supplies multiple viewer backends tailored to different operational requirements. For detailed documentation on each backend, refer to the child pages:

- **[ViewerGL - Interactive OpenGL Viewer](#5.1)**: Real-time native window viewer using `pyglet` and `imgui_bundle`, featuring built-in camera navigation, picking, plotting, and UI overlays [newton/_src/viewer/viewer_gl.py:198-207]().
- **[Alternative Viewer Backends](#5.2)**: Covers offline and specialized export backends including `ViewerRTX` (NVIDIA OVRTX path tracing) [newton/_src/viewer/viewer_rtx.py:140-160](), `ViewerUSD` (UsdGeom scene export) [newton/_src/viewer/viewer_usd.py:77-115](), `ViewerRerun` (Rerun.io telemetry) [docs/guide/visualization.rst:46](), `ViewerViser` (Web/Jupyter visualization) [docs/guide/visualization.rst:49](), `ViewerFile` (binary/JSON state recording) [docs/guide/visualization.rst:35](), and `ViewerNull` (headless execution) [docs/guide/visualization.rst:52]().

Sources: [newton/_src/viewer/viewer_gl.py:198-207](), [newton/_src/viewer/viewer_rtx.py:140-160](), [newton/_src/viewer/viewer_usd.py:77-115](), [docs/guide/visualization.rst:35-55]()

---

## Viewer Architecture and Implementation

The internal architecture of the viewer subsystem relies on high-performance GPU kernels, structured instancing, layer management, and multi-world spatial offsets.

For deep technical details on these internals—including shape batching, instancing buffers, raycasting/picking algorithms, and multi-world offset computations—see **[Viewer Architecture and Implementation](#5.3)**.

Sources: [newton/_src/viewer/viewer.py:60-140](), [newton/_src/viewer/viewer_gl.py:118-195]()

---

