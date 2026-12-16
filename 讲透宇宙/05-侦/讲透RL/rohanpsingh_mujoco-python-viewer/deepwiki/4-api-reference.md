<!-- source: DeepWiki mcp.deepwiki.com · repo rohanpsingh/mujoco-python-viewer · page 4 API Reference · fetched 2026-12-07 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_viewer/callbacks.py](mujoco_viewer/callbacks.py)
- [mujoco_viewer/mujoco_viewer.py](mujoco_viewer/mujoco_viewer.py)

</details>



This page provides complete API documentation for all classes, methods, and parameters available in the mujoco-python-viewer package. It covers the core `MujocoViewer` class interface, input handling system, and visualization capabilities.

For practical usage examples and tutorials, see [Usage Guide](#3). For detailed explanation of the underlying system architecture, see [Core Components](#2).

## Class Hierarchy and Inheritance

The API is structured around a main viewer class that inherits input handling capabilities:

```mermaid
classDiagram
    class Callbacks {
        +_key_callback(window, key, scancode, action, mods)
        +_cursor_pos_callback(window, xpos, ypos)
        +_mouse_button_callback(window, button, act, mods)
        +_scroll_callback(window, x_offset, y_offset)
        -_gui_lock: Lock
        -_paused: bool
        -_render_every_frame: bool
        -_contacts: bool
        -_joints: bool
        -_shadows: bool
    }
    
    class MujocoViewer {
        +__init__(model, data, mode, title, width, height, hide_menus)
        +render()
        +read_pixels(camid, depth)
        +add_marker(**marker_params)
        +add_line_to_fig(line_name, fig_idx)
        +add_data_to_line(line_name, line_data, fig_idx)
        +apply_perturbations()
        +close()
        +model: MjModel
        +data: MjData
        +cam: MjvCamera
        +scn: MjvScene
        +ctx: MjrContext
        +vopt: MjvOption
        +figs: List[MjvFigure]
    }
    
    Callbacks <|-- MujocoViewer
```

Sources: [mujoco_viewer/mujoco_viewer.py:12-23](), [mujoco_viewer/callbacks.py:11-40]()

## MujocoViewer Class API

### Constructor

The `MujocoViewer` class is initialized with MuJoCo model and data objects:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `mujoco.MjModel` | Required | MuJoCo model object |
| `data` | `mujoco.MjData` | Required | MuJoCo data object |
| `mode` | `str` | `'window'` | Rendering mode: `'window'` or `'offscreen'` |
| `title` | `str` | `"mujoco-python-viewer"` | Window title |
| `width` | `int` | `None` | Window width (defaults to monitor width) |
| `height` | `int` | `None` | Window height (defaults to monitor height) |
| `hide_menus` | `bool` | `False` | Whether to hide overlay menus |

Sources: [mujoco_viewer/mujoco_viewer.py:13-21]()

### Core Rendering Methods

```mermaid
graph TB
    subgraph "Rendering Methods"
        A["render()"] --> A1["Window Mode Only"]
        A --> A2["Updates Scene"]
        A --> A3["Renders Frame"]
        A --> A4["Handles Input"]
        
        B["read_pixels(camid, depth)"] --> B1["Offscreen Mode Only"]
        B --> B2["Returns Image Array"]
        B --> B3["Optional Depth Buffer"]
    end
    
    subgraph "Mode Selection"
        C["mode='window'"] --> A
        D["mode='offscreen'"] --> B
    end
    
    C --> C1["Interactive Display"]
    C --> C2["Real-time Input"]
    D --> D1["Headless Rendering"]
    D --> D2["Image Export"]
```

Sources: [mujoco_viewer/mujoco_viewer.py:380-479](), [mujoco_viewer/mujoco_viewer.py:343-378]()

#### `render()`

Renders the current frame for interactive window mode. This method:
- Updates the 3D scene with current physics state
- Processes input events and updates camera
- Renders markers and overlay information
- Displays 2D plotting figures
- Handles frame timing and simulation speed control

**Raises:** `NotImplementedError` if called in offscreen mode

Sources: [mujoco_viewer/mujoco_viewer.py:380-475]()

#### `read_pixels(camid=None, depth=False)`

Captures rendered frame data for offscreen mode.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `camid` | `int` | `None` | Camera ID to render from (-1 for free camera) |
| `depth` | `bool` | `False` | Whether to return depth buffer |

**Returns:** 
- If `depth=False`: `numpy.ndarray` of shape `(height, width, 3)` with RGB data
- If `depth=True`: Tuple of `(rgb_array, depth_array)`

**Raises:** `NotImplementedError` if called in window mode

Sources: [mujoco_viewer/mujoco_viewer.py:343-378]()

### Visualization and Marker Methods

```mermaid
graph LR
    subgraph "Marker System"
        A["add_marker(**kwargs)"] --> A1["Adds to _markers list"]
        A1 --> A2["_add_marker_to_scene(marker)"]
        A2 --> A3["Creates MjvGeom"]
        A3 --> A4["Added to scn.geoms"]
    end
    
    subgraph "Plotting System"
        B["add_line_to_fig(name, idx)"] --> B1["Creates line in figs[idx]"]
        C["add_data_to_line(name, data, idx)"] --> C1["Updates line data"]
        B1 --> D["MjvFigure Rendering"]
        C1 --> D
    end
```

Sources: [mujoco_viewer/mujoco_viewer.py:182-231](), [mujoco_viewer/mujoco_viewer.py:137-181]()

#### `add_marker(**marker_params)`

Adds a visual marker to the scene. Markers are temporary and cleared each frame.

**Common marker parameters:**
- `type`: Geometry type (e.g., `mujoco.mjtGeom.mjGEOM_BOX`)
- `size`: Size array `[x, y, z]`
- `pos`: Position array `[x, y, z]`
- `mat`: Rotation matrix (3x3)
- `rgba`: Color array `[r, g, b, a]`
- `label`: Text label string

Sources: [mujoco_viewer/mujoco_viewer.py:182-183](), [mujoco_viewer/mujoco_viewer.py:185-231]()

#### `add_line_to_fig(line_name, fig_idx=0)`

Creates a new plot line in the specified figure.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_name` | `str` | Required | Unique name for the line |
| `fig_idx` | `int` | `0` | Figure index (0-2) |

**Raises:** `Exception` if line name already exists or is empty

Sources: [mujoco_viewer/mujoco_viewer.py:137-160]()

#### `add_data_to_line(line_name, line_data, fig_idx=0)`

Updates data for an existing plot line.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `line_name` | `str` | Required | Name of existing line |
| `line_data` | `float` | Required | New data point to add |
| `fig_idx` | `int` | `0` | Figure index (0-2) |

**Raises:** `Exception` if line name doesn't exist

Sources: [mujoco_viewer/mujoco_viewer.py:161-181]()

### Physics and Simulation Methods

#### `apply_perturbations()`

Applies user-applied forces and perturbations to the simulation. This method:
- Clears previous applied forces
- Applies pose perturbations from mouse interactions
- Applies force perturbations from user input

Sources: [mujoco_viewer/mujoco_viewer.py:338-341]()

#### `close()`

Properly shuts down the viewer and frees resources:
- Sets `is_alive` to `False`
- Terminates GLFW context
- Frees MuJoCo rendering context

Sources: [mujoco_viewer/mujoco_viewer.py:476-479]()

## Input Handling API

The input system is implemented through callback methods in the `Callbacks` class:

```mermaid
graph TB
    subgraph "Input Events"
        A["GLFW Input Events"] --> B["Key Callback"]
        A --> C["Mouse Button Callback"] 
        A --> D["Cursor Position Callback"]
        A --> E["Scroll Callback"]
    end
    
    subgraph "Input Processing"
        B --> B1["Keyboard Shortcuts"]
        B1 --> B2["Camera Control"]
        B1 --> B3["Simulation Control"]
        B1 --> B4["Visualization Toggles"]
        
        C --> C1["Mouse Button States"]
        C1 --> C2["Object Selection"]
        C1 --> C3["Perturbation Setup"]
        
        D --> D1["Camera Movement"]
        D1 --> D2["Object Manipulation"]
        
        E --> E1["Camera Zoom"]
    end
    
    subgraph "State Updates"
        B2 --> F["Camera State"]
        B3 --> G["Simulation State"]
        B4 --> H["Visualization Options"]
        C2 --> I["Selection State"]
        C3 --> J["Perturbation State"]
        D1 --> F
        D2 --> J
        E1 --> F
    end
```

Sources: [mujoco_viewer/callbacks.py:41-323]()

### Keyboard Controls Reference

The complete keyboard control system is implemented in `_key_callback`:

| Key | Function | State Variable |
|-----|----------|----------------|
| `Tab` | Cycle cameras | `cam.fixedcamid` |
| `Space` | Pause/unpause simulation | `_paused` |
| `Right Arrow` | Advance one step when paused | `_advance_by_one_step` |
| `S` | Slow down simulation | `_run_speed` |
| `F` | Speed up simulation | `_run_speed` |
| `D` | Toggle render every frame | `_render_every_frame` |
| `T` | Capture screenshot | `_image_idx` |
| `C` | Toggle contact forces | `_contacts` |
| `J` | Toggle joint visualization | `_joints` |
| `E` | Cycle reference frames | `vopt.frame` |
| `H` | Toggle menu visibility | `_hide_menus` |
| `R` | Toggle transparency | `_transparent` |
| `G` | Toggle graph overlay | `_hide_graph` |
| `I` | Toggle inertia visualization | `_inertias` |
| `M` | Toggle center of mass | `_com` |
| `O` | Toggle shadows | `_shadows` |
| `V` | Toggle convex hull rendering | `_convex_hull_rendering` |
| `W` | Toggle wireframe | `_wire_frame` |
| `0-5` | Toggle geom groups | `vopt.geomgroup` |
| `Ctrl+S` | Save camera config | CONFIG_PATH |
| `Esc` | Quit application | Window close |

Sources: [mujoco_viewer/callbacks.py:41-152]()

### Mouse Controls Reference

Mouse interaction is handled through multiple callback methods:

```mermaid
graph LR
    subgraph "Mouse Events"
        A["Left Click"] --> A1["Camera Rotation"]
        A --> A2["Object Selection"]
        
        B["Right Click"] --> B1["Camera Translation"]
        B --> B2["Camera Tracking"]
        
        C["Double Click"] --> C1["Object Selection"]
        C --> C2["Camera Lookat"]
        
        D["Scroll"] --> D1["Camera Zoom"]
        
        E["Ctrl + Mouse"] --> E1["Force Perturbation"]
    end
    
    subgraph "Modifiers"
        F["Shift"] --> F1["Horizontal Movement"]
        G["Ctrl"] --> G1["Perturbation Mode"]
    end
```

Sources: [mujoco_viewer/callbacks.py:154-323]()

## Core Data Structures

The viewer manages several key MuJoCo data structures:

| Structure | Type | Purpose |
|-----------|------|---------|
| `model` | `mujoco.MjModel` | Physics model definition |
| `data` | `mujoco.MjData` | Simulation state data |
| `cam` | `mujoco.MjvCamera` | Camera configuration |
| `scn` | `mujoco.MjvScene` | 3D scene representation |
| `ctx` | `mujoco.MjrContext` | Rendering context |
| `vopt` | `mujoco.MjvOption` | Visualization options |
| `pert` | `mujoco.MjvPerturb` | Perturbation state |
| `figs` | `List[mujoco.MjvFigure]` | 2D plotting figures |

Sources: [mujoco_viewer/mujoco_viewer.py:70-90]()

## Configuration and Persistence

The viewer supports camera configuration persistence through YAML files:

```mermaid
graph LR
    A["CONFIG_PATH"] --> B["~/.config/mujoco_viewer/config.yaml"]
    B --> C["Camera Configuration"]
    C --> D["type, fixedcamid, trackbodyid"]
    C --> E["lookat, distance, azimuth, elevation"]
    F["Ctrl+S"] --> G["Save Current Camera"]
    H["Initialization"] --> I["Load Saved Camera"]
```

**Configuration parameters:**
- `type`: Camera type (free, fixed, tracking)
- `fixedcamid`: ID of fixed camera
- `trackbodyid`: ID of body to track
- `lookat`: Camera target position
- `distance`: Camera distance from target
- `azimuth`: Horizontal viewing angle
- `elevation`: Vertical viewing angle

Sources: [mujoco_viewer/mujoco_viewer.py:34-36](), [mujoco_viewer/mujoco_viewer.py:92-128](), [mujoco_viewer/callbacks.py:131-146]()

---

