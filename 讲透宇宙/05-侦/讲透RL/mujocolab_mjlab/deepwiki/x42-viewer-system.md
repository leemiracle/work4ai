<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Viewer System · fetched 2026-12-07 -->

# Viewer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/changelog/native_reward.png](docs/source/_static/changelog/native_reward.png)
- [src/mjlab/viewer/__init__.py](src/mjlab/viewer/__init__.py)
- [src/mjlab/viewer/base.py](src/mjlab/viewer/base.py)
- [src/mjlab/viewer/debug_visualizer.py](src/mjlab/viewer/debug_visualizer.py)
- [src/mjlab/viewer/native/__init__.py](src/mjlab/viewer/native/__init__.py)
- [src/mjlab/viewer/native/keys.py](src/mjlab/viewer/native/keys.py)
- [src/mjlab/viewer/native/viewer.py](src/mjlab/viewer/native/viewer.py)
- [src/mjlab/viewer/native/visualizer.py](src/mjlab/viewer/native/visualizer.py)
- [src/mjlab/viewer/offscreen_renderer.py](src/mjlab/viewer/offscreen_renderer.py)
- [src/mjlab/viewer/viewer_config.py](src/mjlab/viewer/viewer_config.py)
- [src/mjlab/viewer/viser/__init__.py](src/mjlab/viewer/viser/__init__.py)
- [src/mjlab/viewer/viser/overlays.py](src/mjlab/viewer/viser/overlays.py)
- [src/mjlab/viewer/viser/scene.py](src/mjlab/viewer/viser/scene.py)
- [src/mjlab/viewer/viser/term_plotter.py](src/mjlab/viewer/viser/term_plotter.py)
- [src/mjlab/viewer/viser/viewer.py](src/mjlab/viewer/viser/viewer.py)
- [tests/test_native_viewer_actions.py](tests/test_native_viewer_actions.py)
- [tests/test_viewer_tick.py](tests/test_viewer_tick.py)
- [tests/test_viser_conversions.py](tests/test_viser_conversions.py)
- [tests/test_viser_update_policy.py](tests/test_viser_update_policy.py)

</details>



The Viewer System provides interactive 3D visualization of MuJoCo simulations through two primary implementations: a web-based interface built on **Viser** (optimized for remote access and parallel environments) and a **Native** implementation built on MuJoCo's passive viewer (optimized for low-latency local interaction). It handles geometry conversion, manages batched scene updates for multiple parallel environments, and provides debugging tools including arrows, ghost meshes, and contact visualization.

## Architecture Overview

The viewer system consists of three main layers: the geometry conversion pipeline that transforms MuJoCo models to renderable formats, the scene management layer that handles batched visualization state, and the interactive viewer layer that provides playback controls and debugging tools.

Title: Viewer System Component Interaction
```mermaid
graph TB
    subgraph "Interactive Viewer Layer"
        ViserViewer["ViserPlayViewer"]
        NativeViewer["NativeMujocoViewer"]
        BaseViewer["BaseViewer (Abstract)"]
        Server["viser.ViserServer"]
        Controls["Simulation Controls<br/>Play/Pause, Reset, Speed"]
    end

    subgraph "Scene Management Layer"
        MjlabViserScene["MjlabViserScene"]
        DebugVisualizer["DebugVisualizer (Protocol)"]
        NativeVisualizer["MujocoNativeDebugVisualizer"]
        MeshHandles["viser.BatchedGlbHandle"]
        ContactHandles["viser.BatchedMeshHandle"]
    end
    
    subgraph "Geometry Conversion Layer"
        MeshConv["mujoco_mesh_to_trimesh()"]
        PrimConv["create_primitive_mesh()"]
        GroupGeoms["group_geoms_by_visual_compat()"]
        MergeGeoms["merge_geoms()"]
    end
    
    subgraph "Data Sources"
        WpData["mjwarp.Data (GPU)"]
        MjModel["mujoco.MjModel (CPU)"]
        MjData["mujoco.MjData (CPU)"]
    end
    
    ViserViewer -- inherits --> BaseViewer
    NativeViewer -- inherits --> BaseViewer
    
    ViserViewer --> MjlabViserScene
    MjlabViserScene -- implements --> DebugVisualizer
    NativeViewer --> NativeVisualizer
    NativeVisualizer -- implements --> DebugVisualizer

    MjlabViserScene --> GroupGeoms
    GroupGeoms --> MeshConv
    GroupGeoms --> PrimConv
    MergeGeoms --> MjlabViserScene
    
    WpData --> MjlabViserScene
    MjModel --> MjlabViserScene
    MjData --> NativeViewer
```

**Sources:** [src/mjlab/viewer/base.py:148-204](), [src/mjlab/viewer/viser/viewer.py:64-109](), [src/mjlab/viewer/native/viewer.py:121-156](), [src/mjlab/viewer/viser/scene.py:218-242]()

## Interactive Viewer Implementations

### ViserPlayViewer (Web-based)
`ViserPlayViewer` is the primary interactive tool for `mjlab`. It uses a `ThreadPoolExecutor` to handle scene updates asynchronously, preventing the simulation loop from blocking on network I/O [src/mjlab/viewer/viser/viewer.py:97-108](). It supports:
*   **Parallel Environment Visualization**: Can display all environments in a grid or focus on a single index [src/mjlab/viewer/viser/scene.py:481-541]().
*   **Live Plotting**: Integrated `ViserTermPlotter` and `RewardBarPanel` for real-time reward and metric tracking [src/mjlab/viewer/viser/overlays.py:42-84]().
*   **Camera Feeds**: Real-time streaming of `CameraSensor` data into the web UI via `ViserCameraViewer` [src/mjlab/viewer/viser/overlays.py:132-161]().
*   **Checkpoint Management**: A `CheckpointManager` handles discovery and loading of policy checkpoints directly from the GUI [src/mjlab/viewer/viser/viewer.py:38-48]().

### NativeMujocoViewer (Passive)
`NativeMujocoViewer` uses `mujoco.viewer.launch_passive` [src/mjlab/viewer/native/viewer.py:184-190](). It requires copying GPU state from `mjwarp` tensors to CPU `MjData` buffers every frame [src/mjlab/viewer/native/viewer.py:5-21]().
*   **Low Latency**: Direct integration with MuJoCo's C++ rendering.
*   **Interactive Perturbations**: Supports mouse-based forces which are mapped from joint space back to GPU generalized forces `qfrc_applied` [src/mjlab/viewer/native/viewer.py:32-40]().
*   **Reward Plots**: Includes a native plotting system for reward terms using `mujoco.MjvFigure` [src/mjlab/viewer/native/viewer.py:145-154]().

### Playback Logic (BaseViewer)
Both implementations share the `BaseViewer` logic for time-stepping. It uses a **Budget Accumulator** pattern to ensure consistent playback speed across different hardware [src/mjlab/viewer/base.py:20-51]().

| Variable | Role |
| :--- | :--- |
| `_sim_budget` | Tracks accumulated real time that hasn't been simulated yet [src/mjlab/viewer/base.py:177](). |
| `_time_multiplier` | Controls playback speed (e.g., 0.5x, 1x, 2x) [src/mjlab/viewer/base.py:174](). |
| `_was_capped` | Flag set if physics is too slow to keep up with real time [src/mjlab/viewer/base.py:180](). |

**Sources:** [src/mjlab/viewer/base.py:20-68](), [tests/test_viewer_tick.py:49-74](), [src/mjlab/viewer/viser/viewer.py:64-110]()

## Geometry Conversion Pipeline

The conversion pipeline transforms MuJoCo geometry definitions into `trimesh` objects renderable by Viser.

### Mesh Conversion with Texture Support
`mujoco_mesh_to_trimesh()` handles the extraction of vertices, faces, and UV coordinates [src/mjlab/viewer/viser/scene.py:22-23](). 
*   **Vertex Duplication**: For textured meshes, vertices are duplicated per-face to support discontinuous UV mappings [tests/test_viser_conversions.py:212-215]().
*   **Texture Extraction**: Procedural and file-based textures are extracted from `mjModel.tex_data` and converted to images for Viser [tests/test_viser_conversions.py:94-141]().

### Visual Compatibility Grouping
To optimize rendering, `group_geoms_by_visual_compat()` partitions geometries into groups that share the same texture or visual properties [src/mjlab/viewer/viser/scene.py:19-21](). This allows `merge_geoms()` to combine multiple MuJoCo geoms into unified handles [src/mjlab/viewer/viser/scene.py:21-23]().

**Sources:** [src/mjlab/viewer/viser/scene.py:15-26](), [tests/test_viser_conversions.py:37-64](), [src/mjlab/viewer/viser/__init__.py:3-17]()

## Debug Visualization System

The `DebugVisualizer` protocol provides a viewer-agnostic interface for drawing annotations [src/mjlab/viewer/debug_visualizer.py:15-20]().

Title: Debug Visualization Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Arrow["'Draw a force arrow'"]
        Ghost["'Show target pose'"]
        Frame["'Show coordinate axis'"]
    end

    subgraph "Code Entity Space"
        AddArrow["DebugVisualizer.add_arrow()"]
        AddGhost["DebugVisualizer.add_ghost_mesh()"]
        AddFrame["DebugVisualizer.add_frame()"]
        
        MjlabViserScene["MjlabViserScene (Viser)"]
        NativeVis["MujocoNativeDebugVisualizer (Native)"]
        
        BatchedPrim["_BatchedPrimitive"]
        GhostHandle["_ghost_handles_batched"]
    end

    Arrow --> AddArrow
    Ghost --> AddGhost
    Frame --> AddFrame
    
    AddArrow --> MjlabViserScene
    AddArrow --> NativeVis
    
    MjlabViserScene --> BatchedPrim
    MjlabViserScene --> GhostHandle
```

### Implementation Details
*   **Arrows**: Rendered using batched mesh handles. The Viser implementation manages shaft and head geometry separately to allow scaling [src/mjlab/viewer/viser/scene.py:88-139](). The Native implementation uses `mujoco.mjv_connector` [src/mjlab/viewer/native/visualizer.py:75-81]().
*   **Ghost Meshes**: Visualizes a robot at a target `qpos` using transparency. `MjlabViserScene` manages these via `_ghost_handles_batched` to optimize rendering [src/mjlab/viewer/viser/scene.py:255-258]().
*   **Coordinate Frames**: Uses three colored arrows (RGB for XYZ) to represent local coordinate systems [src/mjlab/viewer/debug_visualizer.py:97-123]().

**Sources:** [src/mjlab/viewer/debug_visualizer.py:1-180](), [src/mjlab/viewer/viser/scene.py:218-260](), [src/mjlab/viewer/native/visualizer.py:52-81]()

## Contact Visualization

The viewer can visualize contact points and forces by extracting data from MuJoCo's contact buffer.

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Contact Points** | Managed via `ViserContactOverlays` which orchestrates scene refreshes. | [src/mjlab/viewer/viser/overlays.py:199-211]() |
| **Contact Forces** | Logic residing in the scene implementation to render force vectors. | [src/mjlab/viewer/viser/overlays.py:210-211]() |
| **State Management** | `show_contact_points` and `show_contact_forces` toggles in the scene. | [src/mjlab/viewer/viser/overlays.py:27-36]() |

**Sources:** [src/mjlab/viewer/viser/overlays.py:199-216](), [src/mjlab/viewer/viser/scene.py:218-242]()

## Headless Rendering

For generating videos or high-quality offline renders, the `OffscreenRenderer` provides a non-interactive interface [src/mjlab/viewer/offscreen_renderer.py:18-26]().
*   **Headless Context**: Uses `mujoco.Renderer` to capture frames without a window [src/mjlab/viewer/offscreen_renderer.py:73-75]().
*   **Multi-Env Context**: Supports rendering "extra" neighboring environments via `_get_extra_env_ids` to provide spatial context [src/mjlab/viewer/offscreen_renderer.py:132-150]().
*   **Model Sync**: Uses `sync_model_fields` to ensure domain-randomized visual properties (defined in `VIEWER_MODEL_FIELDS`) are correctly reflected in the host `MjModel` [src/mjlab/viewer/offscreen_renderer.py:161-166]().

**Sources:** [src/mjlab/viewer/offscreen_renderer.py:1-162](), [src/mjlab/viewer/model_sync.py:31-32]()

---

