<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Viewer API · fetched 2026-12-07 -->

# Viewer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/changelog/native_reward.png](docs/source/_static/changelog/native_reward.png)
- [src/mjlab/viewer/base.py](src/mjlab/viewer/base.py)
- [src/mjlab/viewer/debug_visualizer.py](src/mjlab/viewer/debug_visualizer.py)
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



This page provides API reference documentation for viewer classes and utilities used to visualize mjlab simulations. For higher-level information about the visualization system architecture, see page 3.8.

## Overview

The viewer API is organized around several key components that bridge MuJoCo simulation data to web-based and native visualization backends.

| Component | Module | Purpose |
|-----------|--------|---------|
| `BaseViewer` | `mjlab.viewer.base` | Abstract base class defining viewer lifecycle and budget-based timing |
| `ViserPlayViewer` | `mjlab.viewer.viser.viewer` | Web-based 3D viewer with GUI controls, reward plots, and camera feeds |
| `MjlabViserScene` | `mjlab.viewer.viser.scene` | Bridge between `mjviser` and `mjlab` debug visualization |
| `DebugVisualizer` | `mjlab.viewer.debug_visualizer` | Protocol for drawing arrows, spheres, and ghost meshes |
| `NativeMujocoViewer` | `mjlab.viewer.native.viewer` | Native MuJoCo window viewer using passive viewer |
| `mujoco_mesh_to_trimesh` | `mjlab.viewer.viser` | Mesh conversion utility for rendering |

**Sources:** [src/mjlab/viewer/base.py:1-68](), [src/mjlab/viewer/viser/viewer.py:64-75](), [src/mjlab/viewer/viser/scene.py:218-223](), [src/mjlab/viewer/native/viewer.py:1-40]()

## Class Hierarchy

The viewer system uses an abstract `BaseViewer` that handles simulation timing and playback logic, while concrete implementations handle rendering.

### Class Diagram: Viewer Architecture

```mermaid
classDiagram
    class BaseViewer {
        <<abstract>>
        +env: EnvProtocol
        +policy: PolicyProtocol
        +frame_rate: float
        +verbosity: VerbosityLevel
        +setup()*
        +sync_env_to_viewer()*
        +sync_viewer_to_env()*
        +close()*
        +is_running()* bool
        +run()
        +tick() bool
        -_sim_budget: float
        -_process_actions()
        -_step_physics(dt)
    }
    
    class ViserPlayViewer {
        -_server: viser.ViserServer
        -_scene: MjlabViserScene
        -_term_overlays: ViserTermOverlays
        -_camera_overlays: ViserCameraOverlays
        +setup()
        +sync_env_to_viewer()
    }

    class NativeMujocoViewer {
        +mjm: mujoco.MjModel
        +mjd: mujoco.MjData
        +viewer: mujoco.viewer.Handle
        +setup()
        +sync_env_to_viewer()
        -_sync_env_state_to_mjdata()
    }
    
    class MjlabViserScene {
        +env_idx: int
        +debug_visualization_enabled: bool
        +add_arrow(start, end, color)
        +add_ghost_mesh(qpos, model)
        +add_sphere(center, radius, color)
    }
    
    class DebugVisualizer {
        <<interface>>
        +add_arrow()*
        +add_ghost_mesh()*
        +add_sphere()*
        +add_frame()*
        +clear()*
    }
    
    BaseViewer <|-- ViserPlayViewer
    BaseViewer <|-- NativeMujocoViewer
    ViserPlayViewer --> MjlabViserScene
    MjlabViserScene ..|> DebugVisualizer
```

**Sources:** [src/mjlab/viewer/base.py:148-203](), [src/mjlab/viewer/viser/viewer.py:64-114](), [src/mjlab/viewer/viser/scene.py:218-223](), [src/mjlab/viewer/debug_visualizer.py:15-186](), [src/mjlab/viewer/native/viewer.py:121-156]()

## BaseViewer

The `BaseViewer` manages the "Budget Accumulator" pattern to ensure simulation playback speed is independent of hardware performance.

**Location:** [src/mjlab/viewer/base.py:148-322]()

### Timing Logic
The viewer tracks a `_sim_budget` variable. Each `tick()`:
1. Measures real time elapsed since the last tick [src/mjlab/viewer/base.py:179]().
2. Multiplies by the speed setting (e.g., 0.5x, 1x, 2x) and adds to the budget [src/mjlab/viewer/base.py:27]().
3. Calls `env.step()` in a loop, subtracting `step_dt` from the budget until less than one step remains [src/mjlab/viewer/base.py:28-30]().

### Abstract Methods
Subclasses must implement these lifecycle hooks:

| Method | Purpose |
|--------|---------|
| `setup()` | Initialize viewer resources (servers, windows) [src/mjlab/viewer/base.py:195]() |
| `sync_env_to_viewer()` | Push simulation state to the display [src/mjlab/viewer/base.py:197]() |
| `sync_viewer_to_env()` | Pull UI state (e.g., interactive markers) into simulation [src/mjlab/viewer/base.py:199]() |
| `close()` | Cleanup resources [src/mjlab/viewer/base.py:201]() |
| `is_running()` | Check if the viewer loop should terminate [src/mjlab/viewer/base.py:203]() |

**Sources:** [src/mjlab/viewer/base.py:20-51](), [src/mjlab/viewer/base.py:192-203]()

## ViserPlayViewer

A high-performance web viewer using the Viser library. It supports multi-environment visualization and complex GUI overlays.

**Location:** [src/mjlab/viewer/viser/viewer.py:64-215]()

### GUI Components
The viewer organizes its interface into tabs:
- **Controls**: Simulation playback, speed, and reset [src/mjlab/viewer/viser/viewer.py:125-167]().
- **Visualization**: Toggles for contact points, forces, inertia, and joint visualization [src/mjlab/viewer/viser/viewer.py:203-205]().
- **Rewards/Metrics**: Live plotting of reward terms and metrics using `ViserTermPlotter` [src/mjlab/viewer/viser/overlays.py:42-84]().
- **Groups**: Visibility controls for geoms, sites, and actuators [src/mjlab/viewer/viser/viewer.py:214-215]().

### Overlay Management
The viewer uses specialized managers to coordinate updates:
- **ViserTermOverlays**: Manages reward/metric tabs and `RewardBarPanel` [src/mjlab/viewer/viser/overlays.py:42-52]().
- **ViserCameraOverlays**: Manages camera feed widgets and frustum rendering [src/mjlab/viewer/viser/overlays.py:132-139]().
- **ViserDebugOverlays**: Orchestrates `DebugVisualizer` queueing during environment switches [src/mjlab/viewer/viser/overlays.py:178-183]().

**Sources:** [src/mjlab/viewer/viser/viewer.py:119-215](), [src/mjlab/viewer/viser/overlays.py:1-216]()

## Debug Visualization

The `DebugVisualizer` interface allows manager terms to draw 3D primitives without dependency on a specific viewer backend.

### Primitive Support
| Method | Parameters | Description |
|--------|------------|-------------|
| `add_arrow` | `start, end, color, width` | Draws a 3D arrow [src/mjlab/viewer/debug_visualizer.py:54-71]() |
| `add_ghost_mesh` | `qpos, model, alpha` | Renders a semi-transparent robot at a target pose [src/mjlab/viewer/debug_visualizer.py:74-94]() |
| `add_sphere` | `center, radius, color` | Draws a sphere [src/mjlab/viewer/debug_visualizer.py:125-140]() |
| `add_cylinder` | `start, end, radius, color` | Draws a cylinder [src/mjlab/viewer/debug_visualizer.py:143-160]() |
| `add_frame` | `pos, rot, scale` | Draws RGB coordinate axes [src/mjlab/viewer/debug_visualizer.py:97-123]() |

### Implementation Details: MjlabViserScene
`MjlabViserScene` implements this protocol by batching primitives into Viser handles. It handles "baked" appearance fields (`rgba`) and "expanded" geometry fields (`pos`, `quat`, `size`) to optimize rendering across many environments [src/mjlab/viewer/viser/scene.py:218-242]().

**Sources:** [src/mjlab/viewer/debug_visualizer.py:15-186](), [src/mjlab/viewer/viser/scene.py:218-242]()

## Data Flow: Code Entity Space

The following diagram maps high-level visualization requests to the specific code entities that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DrawArrow["'Draw a force arrow'"]
        PlotReward["'Plot the 'upright' reward'"]
        ShowCamera["'Show the head camera feed'"]
    end

    subgraph "Code Entity Space"
        DrawArrow -->|calls| DebugVis["DebugVisualizer.add_arrow()"]
        DebugVis -->|implemented by| ViserScene["MjlabViserScene"]
        ViserScene -->|updates| BatchedMesh["viser.BatchedMeshHandle"]

        PlotReward -->|managed by| TermOverlays["ViserTermOverlays"]
        TermOverlays -->|updates| TermPlotter["ViserTermPlotter"]
        TermPlotter -->|renders| UPlot["viser.GuiUplotHandle"]

        ShowCamera -->|managed by| CamOverlays["ViserCameraOverlays"]
        CamOverlays -->|updates| CamViewer["ViserCameraViewer"]
        CamViewer -->|renders| RawImage["viser.GuiImageHandle"]
    end
```

**Sources:** [src/mjlab/viewer/viser/scene.py:218-223](), [src/mjlab/viewer/viser/overlays.py:42-52](), [src/mjlab/viewer/viser/overlays.py:132-139](), [src/mjlab/viewer/viser/term_plotter.py:43-53]()

## Native MuJoCo Viewer

The `NativeMujocoViewer` provides a local window visualization using MuJoCo's native passive viewer.

**Location:** [src/mjlab/viewer/native/viewer.py:121-206]()

### Synchronization Pattern
Since simulation runs on GPU via `mujoco_warp` but the viewer requires CPU structures, a four-step sync occurs each frame:
1. `_sync_env_state_to_mjdata`: Copy `qpos`, `qvel`, `mocap`, and `xfrc_applied` from GPU to CPU `MjData` [src/mjlab/viewer/native/viewer.py:14-15]().
2. `mj_forward`: Recompute kinematics and collisions on CPU [src/mjlab/viewer/native/viewer.py:16]().
3. `_sync_model_fields`: Sync randomized visual fields (colors, poses) from GPU `sim.model` to CPU `MjModel` [src/mjlab/viewer/native/viewer.py:17-19]().
4. `v.sync()`: Hand buffers to the render thread [src/mjlab/viewer/native/viewer.py:20-21]().

**Sources:** [src/mjlab/viewer/native/viewer.py:5-40](), [src/mjlab/viewer/native/viewer.py:121-156]()

## Mesh Conversion Utilities

The system includes utilities to convert MuJoCo assets into web-compatible formats.

### `mujoco_mesh_to_trimesh`
Converts a MuJoCo mesh (by `geom_idx`) into a `trimesh.Trimesh` object.
- Extracts vertices and faces from `mj_model.mesh_vert` and `mj_model.mesh_face` [src/mjlab/viewer/viser/scene.py:191-199]().
- Handles texture extraction and UV mapping [tests/test_viser_conversions.py:37-64]().
- Supports procedural textures (e.g., checkerboards) [tests/test_viser_conversions.py:94-115]().

### Grouping and Merging
- `group_geoms_by_visual_compat`: Groups geometries that share materials/textures to minimize draw calls [src/mjlab/viewer/viser/scene.py:19]().
- `merge_geoms`: Concatenates multiple geometries into a single mesh handle [src/mjlab/viewer/viser/scene.py:21]().

**Sources:** [src/mjlab/viewer/viser/scene.py:15-24](), [tests/test_viser_conversions.py:7-14](), [src/mjlab/viewer/viser/__init__.py:3-17]()

## Performance and Synchronization

The viewer architecture ensures high throughput while maintaining interactive framerates.

```mermaid
sequenceDiagram
    participant Main as "Viewer Loop (Main Thread)"
    participant Sim as "Simulation (GPU)"
    participant Pool as "ThreadPoolExecutor"
    participant Viser as "Viser Server"

    Main->>Sim: env.step() (Multiple times per budget)
    Main->>Main: sync_env_to_viewer()
    Main->>Pool: submit(scene_update)
    Note over Pool: Runs asynchronously in ViserPlayViewer
    Pool->>Viser: update_batched_meshes()
    Pool->>Viser: update_camera_images()
    Viser-->>Main: UI Actions (Reset, Toggle Pause)
    Main->>Main: _process_actions()
```

**Sources:** [src/mjlab/viewer/base.py:52-68](), [src/mjlab/viewer/viser/viewer.py:97-108](), [tests/test_viewer_tick.py:49-74]()

---

